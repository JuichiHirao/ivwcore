import yaml
import mysql.connector
from data import TvRecordedData
from data import TvProgramData
from data import TvFileData
from data import TvChannelData
from data import TvDisk
from data import TvStoreData
from data import IvWorldData
from data import NlpData


class MysqlBase:

    def __init__(self, logger, is_check: bool = False):
        self.logger = logger
        self.is_check = is_check

        self.max_time = 0
        self.user = ''
        self.password = ''
        self.hostname = ''
        self.dbname = ''
        self.cursor = None

        self.conn = self.get_conn()
        self.cursor = self.conn.cursor()

    def get_conn(self):

        with open('credentials.yml') as file:
            obj = yaml.load(file, Loader=yaml.FullLoader)
            self.user = obj['user']
            self.password = obj['password']
            self.hostname = obj['hostname']
            if len(self.dbname) <= 0:
                self.dbname = obj['dbname']

        return mysql.connector.connect(user=self.user, password=self.password,
                                       host=self.hostname, database=self.dbname)


class TvFileDao(MysqlBase):

    def get_dir_id(self, path: str = ''):
        sql = 'SELECT id FROM tv.real_dir WHERE path = %s '

        self.cursor.execute(sql, (path,))

        rs = self.cursor.fetchall()

        for row in rs:
            return row[0]

        return -1

    def get_where_list(self, where_sql: str = '', param_list: list = []):

        sql = 'SELECT id' \
              '  , contents_id, detail_id, store_id, label ' \
              '  , `name`, source, duration, `time` ' \
              '  , video_info, comment, `size`, priority_num ' \
              '  , file_date, file_status,quality, remark ' \
              '  , rating1, rating2 ' \
              '  , created_at, updated_at ' \
              '  FROM tv.file '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            data = TvFileData()
            data.id = row[0]
            data.contentsId = row[1]
            data.detailId = row[2]
            data.storeId = row[3]
            data.label = row[4]
            data.name = row[5]
            data.source = row[6]
            data.duration = row[7]
            data.time = row[8]
            data.videoInfo = row[9]
            data.comment = row[10]
            data.size = row[11]
            data.priorityNUmber = row[12]
            data.fileDate = row[13]
            data.fileStatus = row[14]
            data.quality = row[15]
            data.remark = row[16]
            data.rating1 = row[17]
            data.rating2 = row[18]
            data.createdAt = row[19]
            data.updatedAt = row[20]

            data_list.append(data)

        return data_list

    def is_exist(self, filename: str = ''):

        sql = 'SELECT id FROM tv.file WHERE name = %s '

        self.cursor.execute(sql, (filename,))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

    def update_time(self, file_data: TvFileData = None):

        if file_data is None:
            return

        sql = 'UPDATE tv.file ' \
              '  SET time = %s ' \
              '  WHERE id = %s '

        self.cursor.execute(sql, (file_data.time, file_data.id))

        self.conn.commit()

    def export(self, file_data: TvFileData = None):

        if file_data is None:
            return

        sql = 'INSERT INTO tv.file (store_id' \
              '  , label, `name`, source, duration ' \
              '  , `time`, video_info, comment, `size` ' \
              '  , file_date, file_status ' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s ' \
              ' )'

        self.cursor.execute(sql, (file_data.storeId
                                  , file_data.label, file_data.name, file_data.source, file_data.duration
                                  , file_data.time, file_data.videoInfo, file_data.comment, file_data.size
                                  , file_data.fileDate, file_data.fileStatus)
                            )

        self.conn.commit()


class TvChannelDao(MysqlBase):

    def clear_table(self):
        sql = """
        drop table tv.channel
        """
        self.cursor.execute(sql)

        self.conn.commit()

        sql = """
        create table tv.channel
        (
            id mediumint auto_increment
                primary key,
            channel_no int null,
            type varchar(128) null,
            name text null,
            rip_id varchar(64) null,
            start_date datetime null,
            end_date datetime null,
            video varchar(255) null,
            voice varchar(255) null,
            rate varchar(128) null,
            detail text null,
            created_at timestamp default CURRENT_TIMESTAMP null,
            updated_at timestamp null on update CURRENT_TIMESTAMP
        );
        """

        self.cursor.execute(sql)

        self.conn.commit()

    def get_where_list(self, where_sql: str = '', param_list: list = []):

        sql = 'SELECT id' \
              '  , contents_id, detail_id, store_id, label ' \
              '  , `name`, source, duration, `time` ' \
              '  , video_info, comment, `size`, priority_num ' \
              '  , file_date, file_status,quality, remark ' \
              '  , rating1, rating2 ' \
              '  , created_at, updated_at ' \
              '  FROM tv.file '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            data = TvProgramData()
            data.id = row[0]
            data.contentsId = row[1]
            data.detailId = row[2]
            data.storeId = row[3]
            data.label = row[4]
            data.name = row[5]
            data.source = row[6]
            data.duration = row[7]
            data.time = row[8]
            data.videoInfo = row[9]
            data.comment = row[10]
            data.size = row[11]
            data.priorityNUmber = row[12]
            data.fileDate = row[13]
            data.fileStatus = row[14]
            data.quality = row[15]
            data.remark = row[16]
            data.rating1 = row[17]
            data.rating2 = row[18]
            data.createdAt = row[19]
            data.updatedAt = row[20]

            data_list.append(data)

        return data_list

    def is_exist(self, channel_no: int = 0):

        sql = 'SELECT channel_no FROM tv.channel WHERE cnannel_no = %s '

        self.cursor.execute(sql, (channel_no,))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

    def export(self, channel_data: TvChannelData = None):

        if channel_data is None:
            return

        sql = 'INSERT INTO tv.channel (channel_no' \
              '  , `type`, `name`, rip_id, start_date' \
              '  , end_date, video, voice, rate ' \
              '  , detail ' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              '  , %s ' \
              ' )'

        self.cursor.execute(sql, (channel_data.channel_no
                                  , channel_data.type, channel_data.name, channel_data.ripId, channel_data.startDate
                                  , channel_data.endDate, channel_data.video, channel_data.voice, channel_data.rate
                                  , channel_data.detail)
                            )

        self.conn.commit()


class TvDao(MysqlBase):

    def get_dir_id(self, path: str = ''):
        sql = 'SELECT id FROM tv.real_dir WHERE path = %s '

        self.cursor.execute(sql, (path,))

        rs = self.cursor.fetchall()

        for row in rs:
            return row[0]

        return -1

    def get_where_list(self, where_sql: str = '', param_list: list = []):

        sql = 'SELECT id' \
              '  , contents_id, detail_id, store_id, label ' \
              '  , `name`, source, duration, `time` ' \
              '  , video_info, comment, `size`, priority_num ' \
              '  , file_date, file_status,quality, remark ' \
              '  , rating1, rating2 ' \
              '  , created_at, updated_at ' \
              '  FROM tv.file '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            data = TvProgramData()
            data.id = row[0]
            data.contentsId = row[1]
            data.detailId = row[2]
            data.storeId = row[3]
            data.label = row[4]
            data.name = row[5]
            data.source = row[6]
            data.duration = row[7]
            data.time = row[8]
            data.videoInfo = row[9]
            data.comment = row[10]
            data.size = row[11]
            data.priorityNUmber = row[12]
            data.fileDate = row[13]
            data.fileStatus = row[14]
            data.quality = row[15]
            data.remark = row[16]
            data.rating1 = row[17]
            data.rating2 = row[18]
            data.createdAt = row[19]
            data.updatedAt = row[20]

            data_list.append(data)

        return data_list

    def is_exist(self, channel_no: int = 0):

        sql = 'SELECT channel_no FROM tv.channel WHERE cnannel_no = %s '

        self.cursor.execute(sql, (channel_no,))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

    def export(self, channel_data: TvChannelData = None):

        if channel_data is None:
            return

        sql = 'INSERT INTO tv.channel (channel_no' \
              '  , `type`, `name`, rip_id, start_date' \
              '  , end_date, video, voice, rate ' \
              '  , detail ' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              '  , %s ' \
              ' )'

        self.cursor.execute(sql, (channel_data.channel_no
                                  , channel_data.type, channel_data.name, channel_data.ripId, channel_data.startDate
                                  , channel_data.endDate, channel_data.video, channel_data.voice, channel_data.rate
                                  , channel_data.detail)
                            )

        self.conn.commit()

    def export_program(self, program_data: TvProgramData = None):

        if program_data is None:
            return

        sql = 'INSERT INTO tv.program (channel_no' \
              '  , channel_seq, `name`, short_name, start_date' \
              '  , start_date_str, end_date, end_date_str, detail' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              ' )'

        self.cursor.execute(sql, (program_data.channelNo
                                  , program_data.channelSeq, program_data.name, program_data.shortName, program_data.startDate
                                  , program_data.startDateStr, program_data.endDate, program_data.endDateStr, program_data.detail
                                  )
                            )

        self.conn.commit()


class TvProgramDao(MysqlBase):

    def clear_table(self):
        sql = """
        drop table tv.program
        """
        self.cursor.execute(sql)

        self.conn.commit()

        sql = """
            create table tv.program
            (
                id mediumint auto_increment
                    primary key,
                channel_no int null,
                channel_seq int null,
                name text null,
                short_name text null,
                start_date datetime null,
                start_date_str varchar(128) null,
                end_date datetime null,
                end_date_str varchar(128) null,
                detail text null,
                created_at timestamp default CURRENT_TIMESTAMP null,
                updated_at timestamp null on update CURRENT_TIMESTAMP
            );
        """

        self.cursor.execute(sql)

        self.conn.commit()

    def get_where_list(self, where_sql: str = '', param_list: list = None):

        sql = 'SELECT id' \
              '  , channel_no, channel_seq, `name`, short_name ' \
              '  , start_date, start_date_str, end_date, end_date_str ' \
              '  , detail ' \
              '  , created_at, updated_at ' \
              '  FROM tv.program '

        if param_list is not None and len(param_list) > 0:
            sql = '{} {}'.format(sql, where_sql)
            self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            one_data = TvProgramData()
            one_data.id = row[0]
            one_data.channelNo = row[1]
            one_data.channelSeq = row[2]
            one_data.name = row[3]
            one_data.shortName = row[4]
            one_data.startDate = row[5]
            one_data.startDateStr = row[6]
            one_data.endDate = row[7]
            one_data.endDateStr = row[8]
            one_data.detail = row[9]
            one_data.createdAt = row[10]
            one_data.updatedAt = row[11]

            data_list.append(one_data)

        return data_list

    def is_exist(self, channel_no: int = 0):

        sql = 'SELECT channel_no FROM tv.channel WHERE cnannel_no = %s '

        self.cursor.execute(sql, (channel_no,))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

    def get_data(self, channel_no: int = -1, channel_seq: int = -1) -> TvProgramData:

        sql = """
          SELECT id
               , channel_no, channel_seq, `name`, short_name
               , start_date, start_date_str, end_date, end_date_str
               , detail, created_at, updated_at
             FROM tv.program WHERE channel_no = %s and channel_seq = %s
        """

        self.cursor.execute(sql, (channel_no, channel_seq))

        rs = self.cursor.fetchall()

        for row in rs:
            program_data = TvProgramData()
            program_data.id = row[0]
            program_data.channelNo = row[1]
            program_data.channelSeq = row[2]
            # program_data.channelName = sheet.cell(row=row_idx, column=col_no_channel_name).value
            program_data.name = row[3]
            program_data.shortName = row[4]
            program_data.startDate = row[5]
            program_data.startDateStr = row[6]
            program_data.endDate = row[7]
            program_data.endDateStr = row[8]
            program_data.detail = row[9]
            program_data.createdAt = row[10]
            program_data.updatedAt = row[11]
            # program_data.print()

            return program_data

        return None

    def export(self, program_data: TvProgramData = None):

        if program_data is None:
            return

        sql = 'INSERT INTO tv.program (channel_no' \
              '  , channel_seq, `name`, short_name, start_date' \
              '  , start_date_str, end_date, end_date_str, detail' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              ' )'

        self.cursor.execute(sql, (program_data.channelNo
                                  , program_data.channelSeq, program_data.name, program_data.shortName, program_data.startDate
                                  , program_data.startDateStr, program_data.endDate, program_data.endDateStr, program_data.detail
                                  )
                            )

        self.conn.commit()

    def update(self, program_data: TvProgramData = None, program_id: int = -1):

        if program_data is None:
            return

        sql = """
          UPDATE tv.program
            SET
              `name` = %s 
              , short_name = %s 
              , start_date = %s 
              , start_date_str = %s 
              , end_date = %s 
              , end_date_str = %s 
              , detail = %s 
            WHERE id = %s
        """

        self.cursor.execute(sql, (program_data.name
                                  , program_data.shortName
                                  , program_data.startDate
                                  , program_data.startDateStr
                                  , program_data.endDate
                                  , program_data.endDateStr
                                  , program_data.detail
                                  , program_id))

        self.conn.commit()


class TvDiskDao(MysqlBase):

    def get_where_list(self, where_sql: str = '', param_list: list = []):

        sql = 'SELECT id' \
              '  , `no`, label, path' \
              '  , created_at, updated_at ' \
              '  FROM tv.disk '
              # '  FROM tv.disk ORDER BY `no`'

        if len(where_sql) > 0:
            sql = f'{sql} {where_sql} ORDER BY `no`'
            self.cursor.execute(sql, param_list)
        else:
            sql = f'{sql} ORDER BY `no`'
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            data = TvDisk()
            data.id = row[0]
            data.no = row[1]
            data.label = row[2]
            data.path = row[3]
            data.createdAt = row[4]
            data.updatedAt = row[5]

            data_list.append(data)

        return data_list

    def export(self, no: int = -1, label: str = '', path: str = ''):

        sql = 'INSERT INTO tv.disk(no, label, path)  VALUES(%s, %s, %s)'

        self.cursor.execute(sql, (no, label, path))

        self.conn.commit()

    def update_no(self, no: int = -1, disk_id: int = -1):

        sql = 'UPDATE tv.disk' \
              '  SET no = %s ' \
              '  WHERE id = %s '

        self.cursor.execute(sql, (no, disk_id))

        self.conn.commit()

    def update_path(self, path: str = '', disk_id: int = -1):

        sql = 'UPDATE tv.disk' \
              '  SET path = %s ' \
              '  WHERE id = %s '

        self.cursor.execute(sql, (path, disk_id))

        self.conn.commit()

    def update_label(self, label: str = '', disk_id: int = -1):

        sql = 'UPDATE tv.disk' \
              '  SET label = %s ' \
              '  WHERE id = %s '

        self.cursor.execute(sql, (label, disk_id))

        self.conn.commit()


class TvFileDao(MysqlBase):

    def get_dir_id(self, path: str = ''):
        sql = 'SELECT id FROM tv.real_dir WHERE path = %s '

        self.cursor.execute(sql, (path,))

        rs = self.cursor.fetchall()

        for row in rs:
            return row[0]

        return -1

    def get_where_list(self, where_sql: str = '', param_list: list = []):

        sql = 'SELECT id' \
              '  , contents_id, detail_id, store_id, label ' \
              '  , `name`, source, duration, `time` ' \
              '  , video_info, comment, `size`, priority_num ' \
              '  , file_date, file_status,quality, remark ' \
              '  , rating1, rating2 ' \
              '  , created_at, updated_at ' \
              '  FROM tv.file '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            data = TvFileData()
            data.id = row[0]
            data.contentsId = row[1]
            data.detailId = row[2]
            data.storeId = row[3]
            data.label = row[4]
            data.name = row[5]
            data.source = row[6]
            data.duration = row[7]
            data.time = row[8]
            data.videoInfo = row[9]
            data.comment = row[10]
            data.size = row[11]
            data.priorityNUmber = row[12]
            data.fileDate = row[13]
            data.fileStatus = row[14]
            data.quality = row[15]
            data.remark = row[16]
            data.rating1 = row[17]
            data.rating2 = row[18]
            data.createdAt = row[19]
            data.updatedAt = row[20]

            data_list.append(data)

        return data_list

    def get_where_list(self, where_sql: str = '', param_list: list = []):

        sql = 'SELECT id' \
              '  , contents_id, detail_id, store_id, label ' \
              '  , `name`, source, duration, `time` ' \
              '  , video_info, comment, `size`, priority_num ' \
              '  , file_date, file_status,quality, remark ' \
              '  , rating1, rating2 ' \
              '  , created_at, updated_at ' \
              '  FROM tv.file '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            data = TvFileData()
            data.id = row[0]
            data.contentsId = row[1]
            data.detailId = row[2]
            data.storeId = row[3]
            data.label = row[4]
            data.name = row[5]
            data.source = row[6]
            data.duration = row[7]
            data.time = row[8]
            data.videoInfo = row[9]
            data.comment = row[10]
            data.size = row[11]
            data.priorityNUmber = row[12]
            data.fileDate = row[13]
            data.fileStatus = row[14]
            data.quality = row[15]
            data.remark = row[16]
            data.rating1 = row[17]
            data.rating2 = row[18]
            data.createdAt = row[19]
            data.updatedAt = row[20]

            data_list.append(data)

        return data_list

    def is_exist(self, filename: str = ''):

        sql = 'SELECT id FROM tv.file WHERE name = %s '

        self.cursor.execute(sql, (filename,))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

    def update_time(self, file_data: TvFileData = None):

        if file_data is None:
            return

        sql = 'UPDATE tv.file ' \
              '  SET time = %s ' \
              '  WHERE id = %s '

        self.cursor.execute(sql, (file_data.time, file_data.id))

        self.conn.commit()

    def export(self, file_data: TvFileData = None, is_check: bool = False):

        if file_data is None:
            return

        sql = 'INSERT INTO tv.file (store_id' \
              '  , label, `name`, source, duration ' \
              '  , `time`, video_info, comment, `size` ' \
              '  , file_date, file_status ' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s ' \
              ' )'

        self.cursor.execute(sql, (file_data.storeId
                                  , file_data.label, file_data.name, file_data.source, file_data.duration
                                  , file_data.time, file_data.videoInfo, file_data.comment, file_data.size
                                  , file_data.fileDate, file_data.fileStatus)
                            )

        if is_check is False:
            self.conn.commit()


class TvDao(MysqlBase):

    def get_dir_id(self, path: str = ''):
        sql = 'SELECT id FROM tv.real_dir WHERE path = %s '

        self.cursor.execute(sql, (path,))

        rs = self.cursor.fetchall()

        for row in rs:
            return row[0]

        return -1

    def get_where_list(self, where_sql: str = '', param_list: list = []):

        sql = 'SELECT id' \
              '  , contents_id, detail_id, store_id, label ' \
              '  , `name`, source, duration, `time` ' \
              '  , video_info, comment, `size`, priority_num ' \
              '  , file_date, file_status,quality, remark ' \
              '  , rating1, rating2 ' \
              '  , created_at, updated_at ' \
              '  FROM tv.file '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            data = TvProgramData()
            data.id = row[0]
            data.contentsId = row[1]
            data.detailId = row[2]
            data.storeId = row[3]
            data.label = row[4]
            data.name = row[5]
            data.source = row[6]
            data.duration = row[7]
            data.time = row[8]
            data.videoInfo = row[9]
            data.comment = row[10]
            data.size = row[11]
            data.priorityNUmber = row[12]
            data.fileDate = row[13]
            data.fileStatus = row[14]
            data.quality = row[15]
            data.remark = row[16]
            data.rating1 = row[17]
            data.rating2 = row[18]
            data.createdAt = row[19]
            data.updatedAt = row[20]

            data_list.append(data)

        return data_list

    def is_exist(self, channel_no: int = 0):

        sql = 'SELECT channel_no FROM tv.channel WHERE cnannel_no = %s '

        self.cursor.execute(sql, (channel_no,))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

    def export(self, channel_data: TvChannelData = None):

        if channel_data is None:
            return

        sql = 'INSERT INTO tv.channel (channel_no' \
              '  , `type`, `name`, rip_id, start_date' \
              '  , end_date, video, voice, rate ' \
              '  , detail ' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              '  , %s ' \
              ' )'

        self.cursor.execute(sql, (channel_data.channel_no
                                  , channel_data.type, channel_data.name, channel_data.ripId, channel_data.startDate
                                  , channel_data.endDate, channel_data.video, channel_data.voice, channel_data.rate
                                  , channel_data.detail)
                            )

        self.conn.commit()

    def export_program(self, program_data: TvProgramData = None):

        if program_data is None:
            return

        sql = 'INSERT INTO tv.program (channel_no' \
              '  , channel_seq, `name`, short_name, start_date' \
              '  , start_date_str, end_date, end_date_str, detail' \
              '  ) ' \
              ' VALUES(%s ' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              ' )'

        self.cursor.execute(sql, (program_data.channelNo
                                  , program_data.channelSeq, program_data.name, program_data.shortName,
                                  program_data.startDate
                                  , program_data.startDateStr, program_data.endDate, program_data.endDateStr,
                                  program_data.detail
                                  )
                            )

        self.conn.commit()


class TvRecordedDao(MysqlBase):

    def get_distinct_disk_no(self):
        # sql = 'SELECT distinct disk_label FROM tv.recorded WHERE disk_no is null OR disk_no <= 0'
        sql = 'SELECT distinct disk_label FROM tv.recorded WHERE disk_no is null'

        self.cursor.execute(sql)
        rs = self.cursor.fetchall()

        disk_list = []
        for row in rs:
            disk_list.append(row[0])

        return disk_list

    def get_where_list(self, where_sql: str = '', param_list: list = None):

        sql = 'SELECT r.id' \
              '  , r.disk_no, r.disk_label, r.seq_no, r.rip_status, r.on_air_date ' \
              '  , r.time_flag, r.`minute`, r.channel_no, r.channel_seq' \
              '  , r.detail, r.`source`, r.remark, p.name ' \
              '  , r.created_at, r.updated_at ' \
              '  FROM tv.recorded r ' \
              '    LEFT JOIN tv.program p' \
              '      ON r.channel_no = p.channel_no AND r.channel_seq = p.channel_seq '
              # '  FROM tv.recorded '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            if param_list is None:
                self.cursor.execute(sql)
            else:
                self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            one_data = TvRecordedData()
            one_data.id = row[0]
            one_data.diskNo = row[1]
            one_data.diskLabel = row[2]
            one_data.seqNo = str(row[3])
            one_data.ripStatus = row[4]
            one_data.onAirDate = row[5]
            one_data.timeFlag = row[6]
            one_data.minute = row[7]
            one_data.channelNo = row[8]
            one_data.channelSeq = row[9]
            one_data.detail = row[10]
            one_data.source = row[11]
            one_data.remark = row[12]
            one_data.programName = row[13]
            one_data.createdAt = row[14]
            one_data.updatedAt = row[15]

            data_list.append(one_data)

        return data_list

    def is_exist(self, disk_label: str = '', seq_no: str = ''):

        sql = 'SELECT channel_no FROM tv.recorded WHERE disk_label = %s and seq_no = %s '

        self.cursor.execute(sql, (disk_label, seq_no))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

    def update_disk_no(self, disk_no: int = -1, disk_label: str = ''):

        if disk_no < -1 or len(disk_label) <= 0:
            return

        sql = """UPDATE tv.recorded 
                   SET disk_no = %s 
                   WHERE disk_label = %s"""

        self.cursor.execute(sql, (disk_no, disk_label))
        affected_rows = self.cursor.rowcount

        self.conn.commit()

        return affected_rows


    def update_all(self, recorded_data: TvRecordedData() = None):

        if recorded_data is None:
            return

        sql = 'UPDATE tv.recorded ' \
              '  SET ' \
              '  disk_no = %s ' \
              '  , disk_label = %s ' \
              '  , seq_no = %s ' \
              '  , rip_status = %s ' \
              '  , on_air_date = %s ' \
              '  , time_flag = %s ' \
              '  , `minute` = %s ' \
              '  , channel_no = %s ' \
              '  , channel_seq = %s ' \
              '  , detail = %s ' \
              '  , `source` = %s ' \
              '  , remark = %s ' \
              '  WHERE id = %s '

        self.cursor.execute(sql, (recorded_data.diskNo, recorded_data.diskLabel, recorded_data.seqNo, recorded_data.ripStatus, recorded_data.onAirDate
                                  , recorded_data.timeFlag, recorded_data.minute, recorded_data.channelNo, recorded_data.channelSeq
                                  , recorded_data.detail, recorded_data.source, recorded_data.remark, recorded_data.id
                                  )
                            )

        self.conn.commit()

    def export(self, recorded_data: TvRecordedData() = None):

        if recorded_data is None:
            return

        sql = 'INSERT INTO tv.recorded (' \
              '  disk_no, disk_label, seq_no, rip_status, on_air_date ' \
              '  , time_flag, `minute`, channel_no, channel_seq' \
              '  , detail, source ' \
              '  ) ' \
              ' VALUES( ' \
              '  %s, %s, %s, %s, %s' \
              '  , %s, %s, %s, %s' \
              '  , %s, %s ' \
              ' )'

        self.cursor.execute(sql, (recorded_data.diskNo, recorded_data.diskLabel, recorded_data.seqNo, recorded_data.ripStatus, recorded_data.onAirDate
                                  , recorded_data.timeFlag, recorded_data.minute, recorded_data.channelNo, recorded_data.channelSeq
                                  , recorded_data.detail, recorded_data.source
                                  )
                            )

        self.conn.commit()


class TvStoreDao(MysqlBase):

    def get_where_list(self, where_sql: str = '', param_list: list = None):

        sql = 'SELECT id' \
              '  , name, path, remark, created_at, updated_at' \
              '  FROM tv.real_dir '

        if len(where_sql) > 0:
            sql = '{} {}'.format(sql, where_sql)
            if param_list is None:
                self.cursor.execute(sql)
            else:
                self.cursor.execute(sql, param_list)
        else:
            self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        data_list = []
        for row in rs:
            one_data = TvStoreData()
            one_data.id = row[0]
            one_data.name = row[1]
            one_data.path = row[2]
            one_data.remark = row[3]
            one_data.createdAt = row[4]
            one_data.updatedAt = row[5]

            data_list.append(one_data)

        return data_list

    def is_exist(self, path: str = ''):

        sql = 'SELECT id FROM tv.real_dir WHERE path = %s'

        self.cursor.execute(sql, (path, ))

        rs = self.cursor.fetchall()

        for row in rs:
            return True

        return False

class IvDao(MysqlBase):

    def __init__(self, logger, is_check: bool = False):
        super().__init__(logger, is_check)

    def get_all(self):

        sql = self.__get_sql_select()
        sql = sql + " ORDER BY post_date "

        self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        iv_data_list = self.__get_list(rs)

        if iv_data_list is None or len(iv_data_list) <= 0:
            return None

        return iv_data_list

    def get_maker_info(self, match_str: str = ''):

        sql = """ SELECT name, label FROM maker WHERE match_str = %s AND deleted = 0 ORDER BY created_at DESC"""

        self.cursor.execute(sql, (match_str,))

        rows = self.cursor.fetchall()

        if rows is not None and len(rows) > 0:
            return rows[0][0], rows[0][1]

        return '', ''

    def get_actress_list(self):

        sql = """ SELECT actress FROM iv_world GROUP BY actress ORDER BY actress """

        self.cursor.execute(sql)

        actress_rows = self.cursor.fetchall()

        if actress_rows is None or len(actress_rows) <= 0:
            return []

        actress_list = []
        for row in actress_rows:
            actress = row[0]
            if actress is None:
                continue
            if ',' in actress:
                comma_list = actress.split(',')
                actress_list.extend(comma_list)
            else:
                actress_list.append(actress)

        return list(set(actress_list))

    def get_where_agreement(self, where):

        sql = self.__get_sql_select()
        sql = sql + where

        self.cursor.execute(sql)

        rs = self.cursor.fetchall()

        javs = self.__get_list(rs)

        if javs is None or len(javs) <= 0:
            return None

        return javs

    def get_list_by_where(self, where: str = '', param_list: list = None):

        sql = self.__get_sql_select()
        sql = sql + where

        if param_list is None or len(param_list) <= 0:
            self.cursor.execute(sql)
        else:
            self.cursor.execute(sql, tuple(param_list))

        rs = self.cursor.fetchall()

        javs = self.__get_list(rs)

        if javs is None or len(javs) <= 0:
            return None

        return javs

    def __get_sql_select(self):
        sql = """
          SELECT id
            , title
            , name
            , post_date
            , package
            , package_url
            , thumbnail
            , thumbnail_url
            , publish_date 
            , actress
            , maker
            , label
            , download_list
            , file_list
            , file_info
            , url
            , rating
            , product_number 
            , is_selection
            , detail
            , created_at
            , updated_at
          FROM iv_world
        """

        return sql

    def __get_list(self, rs):

        iv_data_list = []
        for row in rs:
            iv_data = IvWorldData()
            iv_data.id = row[0]
            iv_data.title = row[1]
            iv_data.name = row[2]
            iv_data.postDate = row[3]
            iv_data.package = row[4]
            iv_data.packageUrl = row[5]
            iv_data.thumbnail = row[6]
            iv_data.thumbnailUrl = row[7]
            iv_data.publishDate= row[8]
            iv_data.actress = row[9]
            iv_data.maker = row[10]
            iv_data.label = row[11]
            iv_data.downloadList = row[12]
            iv_data.fileList = row[13]
            iv_data.fileInfo = row[14]
            iv_data.url = row[15]
            iv_data.rating = row[16]
            iv_data.productNumber = row[17]
            iv_data.isSelection = row[18]
            iv_data.detail = row[19]
            iv_data.createdAt = row[20]
            iv_data.updatedAt = row[21]
            iv_data_list.append(iv_data)

        return iv_data_list

    def delete_by_id(self, id):

        sql = 'delete from iv_world WHERE id = %s'

        self.cursor.execute(sql, (id, ))
        print('    iv_world delete id [{}]'.format(id))

        self.conn.commit()

    def get_exist_id(self, title: str) -> int:

        id = -1
        if title is None or len(title) <= 0:
            return id

        sql = 'SELECT id ' \
              '  FROM iv_world WHERE title = %s '

        self.cursor.execute(sql, (title, ))

        rs = self.cursor.fetchall()

        if rs is not None:
            for row in rs:
                id = row[0]
                break

        return id

    def get_actress(self, id: int) -> str:

        actress = None
        sql = 'SELECT actress' \
              '  FROM iv_world WHERE id = %s '

        self.cursor.execute(sql, (id, ))

        rs = self.cursor.fetchall()

        if rs is not None:
            for row in rs:
                actress= row[0]
                break

        return actress

    def get_exist_id(self, title: str) -> int:

        if title is None or len(title) <= 0:
            return False

        sql = 'SELECT id ' \
              '  FROM iv_world WHERE title = %s '

        self.cursor.execute(sql, (title, ))

        rs = self.cursor.fetchall()
        exist = False

        if rs is not None:
            for row in rs:
                return row[0]

        return -1

    def get_from_title(self, title: str):

        if title is None or len(title) <= 0:
            return None

        where = 'WHERE title = %s'

        sql = self.__get_sql_select()

        sql = sql + where

        self.cursor.execute(sql, (title, ))

        rs = self.cursor.fetchall()

        iv_list = self.__get_list(rs)

        if iv_list is None or len(iv_list) <= 0:
            return None

        return iv_list[0]

    def update_is_selection(self, is_selection: int = -1, iv_id: int = -1, is_check: bool = False):

        sql = 'UPDATE iv_world SET is_selection = %s WHERE id = %s'

        self.cursor.execute(sql,(is_selection, iv_id))

        if is_check is False:
            print('    COMMIT iv_world update is_selection [{}]'.format(is_selection))
            self.conn.commit()
        else:
            print('    ROLLBACK iv_world update is_selection [{}]'.format(is_selection))
            self.conn.rollback()

        return

    def update_image_info(self, iv_data: IvWorldData = None):

        sql = """UPDATE iv_world
          SET package = %s
              , package_url = %s
              , thumbnail = %s
              , thumbnail_url = %s
          WHERE id = %s"""

        self.cursor.execute(sql,(iv_data.package, iv_data.packageUrl, iv_data.thumbnail, iv_data.thumbnailUrl
                                 , iv_data.id))

        self.conn.commit()

        return

    def update_download_list(self, download_list, iv_data_id):

        sql = """UPDATE iv_world
          SET download_list = %s
          WHERE id = %s"""

        self.cursor.execute(sql,(download_list, iv_data_id))

        self.conn.commit()

        return

    def update_package_info(self, package, package_url, iv_data_id):

        sql = """UPDATE iv_world
          SET package = %s, package_url = %s
          WHERE id = %s"""

        self.cursor.execute(sql,(package
                                 , package_url
                                 , iv_data_id))

        self.conn.commit()

        return

    def update_name(self, name, iv_data_id):

        sql = """UPDATE iv_world
          SET name = %s
          WHERE id = %s"""

        self.cursor.execute(sql,(name, iv_data_id))

        if self.is_check is not None and self.is_check is False:
            print(f'    COMMIT iv_world [{iv_data_id}] update name [{name}]')
            self.conn.commit()
        else:
            print(f'    ROLLBACK iv_world [{iv_data_id}] update name [{name}]')
            self.conn.rollback()

        return

    def update_actress(self, actress, iv_data_id):

        sql = """UPDATE iv_world
          SET actress = %s
          WHERE id = %s"""

        self.cursor.execute(sql,(actress, iv_data_id))

        self.conn.commit()

        return

    def update_thumbnail_detail(self, iv_data):

        sql = """UPDATE iv_world
          SET thumbnail = %s, thumbnail_url = %s, detail = %s
          WHERE id = %s"""

        self.cursor.execute(sql,(iv_data.thumbnail
                                 , iv_data.thumbnailUrl
                                 , iv_data.detail
                                 , iv_data.id))

        self.conn.commit()

        return

    def export(self, iv_data):

        sql = """INSERT INTO iv_world
                  (title
                  , post_date
                  , package
                  , package_url
                  , thumbnail
                  , thumbnail_url
                  , download_list
                  , file_list
                  , url
                  , actress
                  , detail
                  )
                  VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

        self.cursor.execute(sql,(iv_data.title
                                 , iv_data.postDate
                                 , iv_data.package
                                 , iv_data.packageUrl
                                 , iv_data.thumbnail
                                 , iv_data.thumbnailUrl
                                 , iv_data.downloadList
                                 , iv_data.fileList
                                 , iv_data.url
                                 , iv_data.actress
                                 , iv_data.detail))

        self.conn.commit()

        sql = 'SELECT id FROM jav WHERE title = %s'

        self.cursor.execute(sql, (iv_data.title, ))

        rs = self.cursor.fetchall()

        iv_id = -1
        if rs:
            for row in rs:
                iv_id = int(row[0])

        return iv_id

class IvMakerDao(MysqlBase):

    def __init__(self, logger, is_check: bool = True):
        super().__init__('', '')
        self.logger = logger
        self.is_check = is_check

    def is_exist(self, match_str: str) -> bool:

        if match_str is None or len(match_str) <= 0:
            return False

        sql = 'SELECT id  FROM maker WHERE match_str = %s and deleted = 0 '

        self.cursor.execute(sql, (match_str, ))

        rs = self.cursor.fetchall()
        exist = False

        if rs is not None:
            for row in rs:
                exist = True
                break

        return exist

    def export(self, maker):

        sql = 'INSERT INTO maker ( ' \
              '  name, match_name, label, match_label, kind ' \
              '  , match_str, match_product_number, site_kind, replace_words ' \
              '  , p_number_gen, registered_by ' \
              '  ) ' \
              '  VALUES ( ' \
              '  %s, %s, %s, %s, %s ' \
              '  , %s, %s, %s, %s ' \
              '  , %s, %s ' \
              '  ) '

        self.cursor.execute(sql, (maker.name, maker.matchName, maker.label, maker.matchLabel, maker.kind
                                  , maker.matchStr, maker.matchProductNumber, maker.siteKind, maker.replaceWords
                                  , maker.pNumberGen, maker.registeredBy
                                  ))

        if self.is_check is None or self.is_check:
            self.conn.rollback()
            self.logger.debug(f"ROLLBACK maker insert {maker}")
        else:
            self.conn.commit()
            self.logger.debug(f"COMMIT maker insert {maker}")


class NlpDao(MysqlBase):

    def get_list_by_where(self, where: str = '', param_list: list = None):

        sql = self.__get_sql_select()
        sql = sql + where

        if param_list is None or len(param_list) <= 0:
            self.cursor.execute(sql)
        else:
            self.cursor.execute(sql, tuple(param_list))

        rs = self.cursor.fetchall()

        nlp_list = self.__get_list(rs)

        if nlp_list is None or len(nlp_list) <= 0:
            return None

        return nlp_list

    def __get_sql_select(self):
        sql = """
          SELECT id
            , label
            , pattern
            , `type`
            , created_at
            , updated_at
          FROM nlp
        """

        return sql

    def __get_list(self, rs):

        nlp_data_list = []
        for row in rs:
            nlp_data = NlpData()
            nlp_data.id = row[0]
            nlp_data.label = row[1]
            nlp_data.pattern = row[2]
            nlp_data.type = row[3]
            nlp_data.createdAt = row[4]
            nlp_data.updatedAt = row[5]
            nlp_data_list.append(nlp_data)

        return nlp_data_list

    def export(self, nlp_data: NlpData = None):

        sql = 'INSERT INTO nlp(label, pattern, `type`) VALUES(%s, %s, %s);'

        self.cursor.execute(sql, (nlp_data.label, nlp_data.pattern, nlp_data.type))
        print(f'    nlp export {nlp_data.label} {nlp_data.pattern} {nlp_data.type}')

        self.conn.commit()


    def delete_by_id(self, id):

        sql = 'delete from nlp WHERE id = %s'

        self.cursor.execute(sql, (id, ))
        # print('    nlp delete id [{}]'.format(id))

        self.conn.commit()
