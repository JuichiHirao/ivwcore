import re
from fugashi import Tagger
from db import IvDao, NlpDao


class FugashiCustomize:

    def __init__(self, logger, is_check: bool = False):
        self.iv_dao = IvDao(logger, is_check)
        self.nlp_dao = NlpDao(logger, is_check)

        self.tagger = Tagger()  # unidic-lite を自動利用

        # 見た目が名前っぽい文字（必要なら緩め/厳しく調整）
        self.NAME_CHARS = re.compile(r"^[\u4E00-\u9FFF\u3400-\u4DBF\u3040-\u309F\u30A0-\u30FF\uFF65-\uFF9F\u30FC]+$")
        self.MIDDOTS = {"・", "･"}

        # 明らかにタイトル/一般語のNG（ユーザー辞書として増やせます）
        #   INSERT INTO scraping.nlp (label, pattern, type) VALUES ('NG_PHRASES', 'ヴィーナス・テルメ体洗い', 'fugashi');
        self.NG_PHRASES = set()
        self.NG_SUBSTR = {"レッスン", "カラダ", "美女", "伝説"}  # サブ文字列での除外

        # NG_PHRASES = {}
        ng_phrases_list = self.nlp_dao.get_list_by_where('WHERE label = %s', ['NG_PHRASES'])
        if ng_phrases_list is None or len(ng_phrases_list) <= 0:
            pass
        else:
            for ng_phrases in ng_phrases_list:
                self.NG_PHRASES.add(ng_phrases.pattern)

    def _pos_tuple(self, tok):
        f = tok.feature
        if isinstance(f, str):
            parts = f.split(',')
            return (parts[0] if len(parts) > 0 else "",
                    parts[1] if len(parts) > 1 else "",
                    parts[2] if len(parts) > 2 else "")
        return (getattr(f, "pos1", "") or getattr(f, "pos", ""),
                getattr(f, "pos2", ""),
                getattr(f, "pos3", ""))

    def is_person_token(self, tok) -> bool:
        pos1, pos2, pos3 = self._pos_tuple(tok)
        return pos1 == "名詞" and pos2 == "固有名詞" and str(pos3).startswith("人名")

    def is_name_like(self, tok) -> bool:
        # 「見た目」だけで人名っぽいか（取り過ぎるならここを弱める）
        return bool(self.NAME_CHARS.match(tok.surface))

    def _norm(self, s: str) -> str:
        # 中点・空白・各種ダッシュ・括弧を除去（前回と同じでOK）
        s = re.sub(r"[・･\s\u2010-\u2015\-—–\[\]\(\)【】『』「」]", "", s)
        return s

    def _clean(self, names: list[str]) -> list[str]:
        """ 記号だけ/短すぎ/NG語を除去して一意化 """
        out = []
        seen = set()
        for s in names:
            if s in self.NG_PHRASES or any(x in s for x in self.NG_SUBSTR):
                continue
            core = self._norm(s)
            # 2文字未満や日本語文字を含まないものは捨てる
            if len(core) < 2 or not self.NAME_CHARS.match(core):
                continue
            key = core  # 正規化キーで重複排除
            if key not in seen:
                seen.add(key)
                out.append(s.strip())
        return out

    def dedupe_by_inclusion(self, names: list[str]) -> list[str]:
        """
        正規化キーで比較し、短い名前が長い名前に「完全に含まれる」場合は短い方を削除。
        例: ['夏芽エレナ','エレナ','夏芽'] → ['夏芽エレナ']
            ['栗山ことね','栗山'] → ['栗山ことね']
        """
        # 長い順に見て、既に採用済みのキーに包含されるものを捨てる
        pairs = [(n, self._norm(n)) for n in names]
        pairs.sort(key=lambda x: len(x[1]), reverse=True)  # 長い→短い

        kept = []
        kept_keys = []
        for orig, key in pairs:
            # すでに残したいずれかのキーに「完全に含まれる」ならスキップ
            if any(key in kk for kk in kept_keys):
                continue
            kept.append(orig)
            kept_keys.append(key)

        # 見やすさのため、元出現順に並べ替える（不要ならこの行は外してOK）
        order = {name: i for i, name in enumerate(names)}
        kept.sort(key=lambda s: order.get(s, 1e9))
        return kept

    def get_white_actress_list(self):
        actress_list = self.iv_dao.get_actress_list()
        white_actress_list = []
        for actress in actress_list:
            if len(actress) <= 0:
                continue
            if actress is None:
                continue
            re_target = '[0-9A-Za-z]{1,20}'
            m_target = re.fullmatch(re_target, actress)
            if m_target:
                continue

            if ',' in actress:
                actress_list = actress.split(',')
                for act in actress_list:
                    if len(act.strip()) <= 0:
                        continue
                    white_actress_list.append(act.strip())
            else:
                white_actress_list.append(actress)
        return {str(x) for x in white_actress_list}
        # return white_actress_list

    def find_whitelist_mentions(self, text: str, names: set[str]) -> set[str]:
        norm_text = self._norm(text)
        hit = set()
        for name in names:
            if self._norm(name) in norm_text:
                hit.add(name)
        return hit


    def extract_persons(self, text: str) -> list[str]:
        toks = list(self.tagger(text))
        n = len(toks)
        results: list[str] = []

        i = 0
        while i < n:
            # 1) 起点は "人名トークン" のみ（安全）
            if not self.is_person_token(toks[i]):
                i += 1
                continue

            # 2) 左へ拡張：直前が中点 or 名前っぽければ巻き取る（姓が一般固有名詞の救済）
            start = i
            while start - 1 >= 0:
                prev = toks[start - 1]
                if prev.surface in self.MIDDOTS or self.is_name_like(prev):
                    start -= 1
                else:
                    break

            # 3) 右へ拡張：中点 / 人名トークン / 名前っぽいトークンを連結
            end = i + 1
            while end < n:
                cur = toks[end]
                if cur.surface in self.MIDDOTS or self.is_person_token(cur) or self.is_name_like(cur):
                    end += 1
                else:
                    break

            span = "".join(t.surface for t in toks[start:end]).strip("・･")
            results.append(span)
            i = end

        # 4) ホワイトリスト命中を合流
        names: set[str] | None
        names = self.get_white_actress_list()
        if names:
            results.extend(self.find_whitelist_mentions(text, names))

        # 5) 強めのクレンジング & 重複排除
        results = self._clean(results)  # 記号/NG語/重複(正規化キー)の基本クレンジング
        results = self.dedupe_by_inclusion(results)  # ⬅ これを追加

        return results