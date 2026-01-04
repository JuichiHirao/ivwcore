import re
import spacy

from data import NlpData
from db import IvDao, NlpDao


class Nlp:
    def __init__(self, logger):
        self.logger = logger
        self.nlp = spacy.load("ja_core_news_lg")

        self.ruler = self.nlp.add_pipe("entity_ruler", before="ner")

        self.iv_dao = IvDao()
        self.nlp_dao = NlpDao()

        self.add_person_from_actress_list()
        self.add_not_person_from_nlp()

    def export_nlp_list(self):
        """
        exclude_ruler_listの形式でdbへexport用（最初の1回のみ使用）
        :return:
        """

        exclude_ruler_list = [
            {"label": "NOT_PERSON", "pattern": "Wonder H ワンダーH [MKV/"},
            {"label": "NOT_PERSON", "pattern": "APRI-0062] Arisa Fukunaga"}]

        for nlp_dict in exclude_ruler_list:
            nlp_data = NlpData()
            nlp_data.label = nlp_dict['label']
            nlp_data.pattern = nlp_dict['pattern']
            nlp_data.type = 'iv_world'
            self.nlp_dao.export(nlp_data)

    def add_person_from_actress_list(self):
        actress_list = self.iv_dao.get_actress_list()
        patterns_dict_list = []
        for actress in actress_list:
            if len(actress) <= 0:
                continue
            if actress is None:
                continue
            re_target = '[0-9A-Za-z]{1,20}'
            m_target = re.fullmatch(re_target, actress)
            if m_target:
                continue
            patterns_dict_list.append({ "label": "PERSON", "pattern": actress })

        self.ruler.add_patterns(patterns_dict_list)

        self.logger.info(f'actress_list {len(actress_list)}')

    def add_not_person_from_nlp(self):
        exclude_list = self.nlp_dao.get_list_by_where('WHERE label = %s', ['NOT_PERSON'])
        patterns_dict_list = []
        for exclude_data in exclude_list:
            patterns_dict_list.append({"label": exclude_data.label, "pattern": exclude_data.pattern})

        exclude_ruler = self.nlp.add_pipe("entity_ruler",
                                     name="exclude_ruler",
                                     after="ner",
                                     config={ "overwrite_ents": True})

        exclude_ruler.add_patterns(patterns_dict_list)
