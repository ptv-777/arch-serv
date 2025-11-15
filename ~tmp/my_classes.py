import re

class clPath:
    def __init__(self, Astr = ''):
        self.pathRoot = Astr # 
        #self.pRootLen = 0 #

    def __del__(self):
        pass

    def setDirFIO(self, AStr):
        self.dirFIO_begin
        self.dirIsNew = bool(re.search(r'\([МЖ]\, \d{4}\.\d{2},\d{2}\)', AStr)) # имеет ли директория новый формат


    def setSex(self, AStr):
        self.sex = AStr
    def setBirthday(self, AStr):
        self.birthday = self.formatDate(AStr)
    def setStudyDate(self, AStr):
        self.studyDate = self.formatDate(AStr)
    def setStudyID(self, AStr):
        if bool(re.match(r'\d+')):
            self.studyID = AStr
        else:
            self.studyID = ''
    def setSeriesDesc(self, AStr):
        self.seriesDesc = AStr
    





    def formatDate(AStr):
        if bool(re.match(r'\d{8}', AStr)):
            return f"{AStr[:4]}.{AStr[4:6]}.{AStr[6:]}"
        elif bool(re.match(r'\d{4}\.\d{2}\.\d{2}', AStr)):
            return AStr
        else:
            return ''
