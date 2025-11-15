########################################################################### !!! - важный комментарий ###########################################################################

import pydicom      # модуль для ДИКОМ
import os           # Для работы с ФС
os.system(r"cls")   # Для расскраски консоли вне IDE
import sqlite3      # Для SQLite
from pathlib import Path, PurePath #новее os
import shutil       # Для копирования
import datetime

from traceback import print_exc
from types import NoneType
import time
import sys

import subprocess

import my_function as my #import my_function

##### КОНСТАНТЫ =================================================================================
##### Шаблоны вариантов ответов при получении ошибки считывания значения в DICOM-файле ---      #

vTemplateDICMErrWO1 = "БН"                                                               #      #
vTemplateDICMErrWO2 = "_БН"                                                              #      #
vTemplateDICMErrWO3 ="БезИмени"                                                          #      #
vTemplateDICMErrNumber = "---"                                                           #      #
vTemplateDICMErrDate = "--------"                                                        #      #
vTemplateDICMErrX = "X"                                                                  #      #
vTemplateDICMErrUID = "---.---.---"                                                      #      #
#-----------------------------------------------------------------------------------------      #
#================================================================================================

def fMain(): #===========DICOM======================================================================================================================================================================================================
    vTime1 = datetime.datetime.now() # Начало отсчета
    print(f"\u001b[35;1m\n{vTime1} -----------------DICOM--------------\033[0m") # Принт заголовка в консоле
    vPathRoot = r"D:\~TMP\SRC"    # Корень
    #vPathRoot = vNetworkPath                                        # Корень
    # vPathTrash = "_TRASH" # Путь для файлов, отличных от DICOM
    vPathTrash = "_#"       # Путь для файлов, отличных от DICOM
    # vPathLog = "_LOG"     # Путь для логов
    vPathLog = "_~"         # Путь для логов
    Path(PurePath(vPathRoot).joinpath(vPathLog)).mkdir(parents=True, exist_ok=True) # Создание папки для логов
    vFileLog = PurePath(vPathRoot).joinpath(vPathLog, f"log_{datetime.datetime.now().strftime("%Y.%m.%d_%H-%M-%S")}.txt") # Сборка имени лог-файла
    Path(vFileLog).touch(exist_ok=True) # Создание лог-файла
    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   <!!!> - уровень важности сообщения (больше = важнее)\n", file=f) # Лог (заметки)

    ##### Быстрое получение значения тега ---------------------------------------------------
    def fDICOMRead(vDICOMRead, vDICOMReadHex1, vDICOMReadHex2, vDICOMReadValueOutErr):      #
        try:                                                                                #
            vDICOMReadValueIn = vDICOMRead[vDICOMReadHex1, vDICOMReadHex2].value            #
            if vDICOMReadValueIn == "":                                                     #
                vDICOMReadValue = vDICOMReadValueOutErr                                     #
            else:                                                                           #
                vDICOMReadValue = vDICOMReadValueIn                                         #
        except:                                                                             #
            vDICOMReadValue = vDICOMReadValueOutErr                                         #
        return vDICOMReadValue                                                              #
    #----------------------------------------------------------------------------------------

    ##### Обработка DICOM-файла >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def fDICM(vFileRawPath):
        ##### Проверка на DICM-сигнатуру ------------------------------------------------------------------------------------------------------------------------------------------
        with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t{vFileRawPath}", file=f) # Лог (имя файла)
        with open(vFileRawPath, 'rb') as fRead: vHexData = fRead.read(132).hex()[129*2-2:132*2]             # Считать место сигнатуры DICM
        try: vHexDICOM = bytearray.fromhex(str(vHexData)).decode()                                          # Перевод в ANCII
        except: vHexDICOM = PurePath(vFileRawPath).suffix                                                   # !!! Устаревшее решение (сейчас можно
        # всё что угодно присвоить или заменить на "break")

        def fTrash(vStat): ##### Если файл не DICOM или пустой DICOM --------------------------------------------------------------------------------------------------------------
            def fMoveTrashIn(vFileMovePath, vAction=0): ##### Перемещение файла из корзины ----------------------------------------------------------------------------------------
                Path(vFileMovePath).mkdir(parents=True, exist_ok=True)                 # Создаем папку
                vFileTrashToName = PurePath(vFileRawPath).name                         # Имя файла (не путь)
                if vAction == "broken":                                                # Если файл помечен как битый
                    vFileTrashToName = f"broken_{vFileTrashToName}"                    # Приставка для битого файла
                vFilePreparedPath = PurePath(vFileMovePath).joinpath(vFileTrashToName) # Собираем название пути
                vFileTrashToCopyNum = 0                                                # Суффикс копии
                while Path(vFilePreparedPath).exists(follow_symlinks=False):           # !!! Определение суффикса для одноименного файла (нет проверки на идентичность файлов в мусоре - могут появиться дубли)
                    vFileTrashToCopyNum += 1                                           # Номер копии
                    vFileTrashToSuffix = PurePath(vFileRawPath).suffix                 # Расширение файла
                    vFilePreparedPath = PurePath(vFileMovePath).joinpath(f"{vFileTrashToName} [{vFileTrashToCopyNum}]{vFileTrashToSuffix}") # Название одноименного файла
                shutil.move(vFileRawPath, vFilePreparedPath)                           # Перемещаем файл
                return vFilePreparedPath                                               # Для записи лога - переменная еще не существует (костыль?)
            match vStat: ##### Какая корзина перебирается ---------------------------------------------------------------------------------------------------------------------------
                case "Global":  # Глобальная корзина (_#)
                    print(f"\r\t\t\u001b[33;1mНе DICOM-файл: \033[0m{vFileRawPath}")              # Принт о не нужном файле
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tНе DICOM-файл", file=f) # Лог (обнаружен мусор)
                    vPathTrashIn = PurePath(PurePath(vFileRawPath).parent).relative_to(vPathRoot) # Часть пути куда перемещать
                    vFileMovePath = PurePath(vPathRoot).joinpath(vPathTrash, vPathTrashIn)        # Путь куда перемещать
                    vFilePreparedPath = fMoveTrashIn(vFileMovePath)                               # Перемещение мусора + инфа для лога
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tПеремещаем {vFileRawPath} в мусор --> {vFilePreparedPath}", file=f) # Лог ("перенос в мусор")
                    ##### Чтение сигнатуры для OSI -------------------------------------
                    # with open(vFileRawPath, 'rb') as fRead:  # Читать файл
                    ###     vHexData = fRead.read(132).hex()[129 * 2 - 2:132 * 2]  # Считать место сигнатуры DICM
                    # try: vHexDICOM = bytearray.fromhex(str(vHexData)).decode()  # Перевод в ANCII
                    # except: break
                    #
                    # 0x8001 0x8801 0x9001 CD001 4344303031
                    ##### Перемещение мусора ------------------------------------
                    # print(f"\u001b[36;1m\t\t\tНе DICM-файл: \033[0m{vFileRawPath}")
                    # match PurePath(vFileRawPath).suffix:
                    #     case ".jpg" | ".jpeg" | ".png":
                    #         current_timestamp = Path(vFileRawPath).stat().st_birthtime
                    #         c_time = datetime.datetime.fromtimestamp(current_timestamp)
                    #         vFileCreated = f"_{c_time.year}{c_time.month}{c_time.day}"
                    #         vFileMovePath = PurePath(vDirFIO).joinpath(vFileCreated)  # Путь куда копировать
                    #     case _:
                    #         vPathTrashIn = PurePath(vDirRoot).relative_to(vPathRoot) # Часть пути куда копировать
                    #         vFileMovePath = PurePath(vPathRoot).joinpath(vPathTrash, vPathTrashIn)  # Путь куда копировать
                    # Path(vFileMovePath).mkdir(parents=True, exist_ok=True)          # Создаем путь (папку) до файла
                    # vFilePreparedPath = PurePath(vFileMovePath).joinpath(vFile)         # Собираем название пути копирования
                case "Global_broken":  # Глобальная корзина (_#) - битый DICOM-файл
                    print(f"\r\t\t\u001b[33;1mБитый DICOM-файл: \033[0m{vFileRawPath}")           # Принт о битом файле
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tБитый DICOM-файл", file=f) # Лог (обнаружен мусор)
                    vPathTrashIn = PurePath(PurePath(vFileRawPath).parent).relative_to(vPathRoot) # Часть пути куда перемещать
                    vFileMovePath = PurePath(vPathRoot).joinpath(vPathTrash, vPathTrashIn)        # Путь куда перемещать
                    vFilePreparedPath = fMoveTrashIn(vFileMovePath, "broken")                     # Перемещение мусора + инфа для лога
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tПеремещаем {vFileRawPath} в мусор --> {vFilePreparedPath}", file=f) # Лог ("перенос в мусор")
                case "Local": # Локальная корзина (_TrashLocal)
                    print(f"\r\t\t\u001b[33;1mНестандартный DICOM-файл: \033[0m{vFileRawPath}") # Принт о нестандартном DICOM-файле
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tНестандартный DICOM-файл", file=f) # Лог (обнаружен нестандартный DICOM-файл)
                    vFileMovePath = PurePath(vDirFIO).joinpath("_TrashLocal")                   # Путь куда перемещать
                    vFilePreparedPath = fMoveTrashIn(vFileMovePath)                             # Перемещение нестандартного DICOM-файл + инфа для лога
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tПеремещаем {vFileRawPath} в ЛОКАЛЬНЫЙ мусор --> {vFilePreparedPath}", file=f) # Лог ("перенос в локальную корзину")

        ##### Распределение файлов **************************************************************************************************************************************************************************************************
        if vHexDICOM == "DICM": # Если нужная сигнатура, ...
            try: # Ловим битый файл
                vDICOMRead = pydicom.dcmread(vFileRawPath) # Читаем содержимое DICOM-файла
            except: # отправляем в корзину с пометкой
                fTrash("Global_broken")
                return # Выходим из условия - это "не DICOM-файл"
            ##### Сбор нового названия папки ----------------------------------------------------------------------------------------------------------------------------------------------
            vStudyDescription = fDICOMRead(vDICOMRead, 0x0008, 0x1030, vTemplateDICMErrWO1)  # Название исследования
            vSeriesDescription = fDICOMRead(vDICOMRead, 0x0008, 0x103E, vTemplateDICMErrWO2) # Название серии
            vSeriesNum = fDICOMRead(vDICOMRead, 0x0020, 0x0011, vTemplateDICMErrNumber)      # Номер серии
            vStudyDate = fDICOMRead(vDICOMRead, 0x0008, 0x0020, vTemplateDICMErrDate)        # Дата исследования
            if vStudyDate != vTemplateDICMErrDate: # Если есть дата, ...
                try: # Если читаем
                    vStudyDate = datetime.datetime.strptime(vStudyDate, "%Y%m%d").strftime("%Y-%m-%d") # ...меняем формат даты
                except: # Если не читаем
                    vStudyDate = vTemplateDICMErrDate # ...ставим по умолчанию значение

            ##### UID нового файла -----------------------------
            vStudyUIDNew = fDICOMRead(vDICOMRead, 0x0020, 0x000D, vTemplateDICMErrUID)    # UID исследования
            vSeriesUIDNew = fDICOMRead(vDICOMRead, 0x0020, 0x000E, vTemplateDICMErrUID)   # UID серии
            vInstanceUIDNew = fDICOMRead(vDICOMRead, 0x0008, 0x0018, vTemplateDICMErrUID) # UID экземпляра

            # if vStudyDescription == "БН" and vSeriesDescription == "_БН" and vSeriesNum == "---" and vStudyDate == "--------" and vStudyUIDNew == "---" and vSeriesUIDNew == "---" and vInstanceUIDNew == "---":  # Подозрительно пустой файл - в мусор
            if vStudyUIDNew == vTemplateDICMErrUID and vSeriesUIDNew == vTemplateDICMErrUID and vInstanceUIDNew == vTemplateDICMErrUID: # Подозрительно пустой файл - в мусор
                fTrash("Global") # В мусор
            # elif vStudyDescription == vTemplateDICMErrWO1 and vSeriesDescription == vTemplateDICMErrWO2 and vSeriesNum == vTemplateDICMErrNumber and vStudyDate == vTemplateDICMErrDate: # Если нестандартный DICOM-файл
            elif vStudyDescription == vTemplateDICMErrWO1 and vSeriesDescription == vTemplateDICMErrWO2 and vStudyDate == vTemplateDICMErrDate: # Если нестандартный DICOM-файл
                fTrash("Local") # Перемещение в исследование с такой же датой
            else: # Если стандартный DICOM-файл
                # Исключить запрещенные символы в пути через replace replace"ов ---------------------------------------------------------------------------------------------------------------------------------------------------------
                vDirStudy = f"_{vStudyDate} ({vStudyDescription})".replace('\\', '_').replace('/', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('\"', '_').replace('<', '_').replace('>', '_').replace('|', '_')  #
                vDirSeries = f"{vSeriesDescription} [{vSeriesNum}]".replace('\\', '_').replace('/', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('\"', '_').replace('<', '_').replace('>', '_').replace('|', '_') #
                vFileMovePath = PurePath(vDirFIO).joinpath(vDirStudy, vDirSeries)  # Новый путь для перемещения                                                                                                                         #
                ##### Сбор нового названия файла ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
                vPatientName = fDICOMRead(vDICOMRead, 0x0010, 0x0010, vTemplateDICMErrWO3)       # ФИО пациента                                                                                                                         #
                vPatientSex = fDICOMRead(vDICOMRead, 0x0010, 0x0040, vTemplateDICMErrX)          # Пол пациента                                                                                                                         #
                vPatientBirthDate = fDICOMRead(vDICOMRead, 0x0010, 0x0030, vTemplateDICMErrDate) # ДР пациента                                                                                                                          #
                if vPatientBirthDate != vTemplateDICMErrDate:                                    # Если есть дата, ...                                                                                                                  #
                    vPatientBirthDate = datetime.datetime.strptime(vPatientBirthDate, "%Y%m%d").strftime("%Y-%m-%d") # ...меняем формат даты                                                                                            #
                vInstanceNum = fDICOMRead(vDICOMRead, 0x0020, 0x0013, vTemplateDICMErrNumber)    # Номер экземпляра                                                                                                                     #
                vNameTemplate = f"{vPatientName} ({vPatientSex}_{vPatientBirthDate}) [{vInstanceNum}".replace('\\', '_').replace('/', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('\"', '_').replace('<', '_').replace('>', '_').replace('|', '_') # Исключить запрещенные символы в пути #
                vFileMoveName = f"{vNameTemplate}].dcm" # Сборка имени                                                                                                                                                                  #
                vFilePreparedPath = PurePath(vFileMovePath).joinpath(vFileMoveName) # Название нового файла                                                                                                                             #
                #------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
                Path(vFileMovePath).mkdir(parents=True, exist_ok=True)  # Создаем путь (папку) до файла
                ##### Сравнение одноименных файлов (имя > UIDs > старее оставлять) Old = vFilePreparedPath, New = vFileRawPath ============================================================================================================
                vInstanceCopy = 0 # Суффикс копии                                                                                                                                                                                         #
                if Path(vFilePreparedPath).exists(follow_symlinks=False): # Если файл существует, то создаем новое имя                                                                                                                    #
                    # UID старого файла ---------------------------------------------------------------------------------                                                                                                                 #
                    vDICOMReadOld = pydicom.dcmread(vFilePreparedPath) # Читаем содержимое DICOM-файла                  |                                                                                                                 #
                    vStudyUIDOld = fDICOMRead(vDICOMReadOld, 0x0020, 0x000D, vTemplateDICMErrUID)    # UID исследования |                                                                                                                 #
                    vSeriesUIDOld = fDICOMRead(vDICOMReadOld, 0x0020, 0x000E, vTemplateDICMErrUID)   # UID серии        |                                                                                                                 #
                    vInstanceUIDOld = fDICOMRead(vDICOMReadOld, 0x0008, 0x0018, vTemplateDICMErrUID) # UID экземпляра   |                                                                                                                 #
                    # ---------------------------------------------------------------------------------------------------                                                                                                                 #
                    vFileOldMTime = Path(vFilePreparedPath).lstat().st_mtime # Время ИЗМЕНЕНИЯ старого файла (время создания будет другим т.к. идет копирование, а не перенос)                                                            #
                    vFileNewMTime = Path(vFileRawPath).lstat().st_mtime      # Время ИЗМЕНЕНИЯ нового файла (время создания будет другим т.к. идет копирование, а не перенос)                                                             #
                    # Действия по перемещению, если файл существует --------------------------------------------------------------------------------------------------------------------------------------------------------------------- #
                    if vStudyUIDOld != vStudyUIDNew or vSeriesUIDOld != vSeriesUIDNew or vInstanceUIDOld != vInstanceUIDNew: # Если UID все одинаковые, ...                                                                             | #
                        while Path(vFilePreparedPath).exists(follow_symlinks=False): # ...Если файл существует, то...                                                                                                                   | #
                            vInstanceCopy += 1 # Номер будущей копии                                                                                                                                                                    | #
                            vFilePreparedPath = PurePath(vFileMovePath).joinpath(f"{vNameTemplate}_{vInstanceCopy}].dcm") # ...добавляем индекс и проверяем еще раз                                                                     | #
                        shutil.move(vFileRawPath, vFilePreparedPath) # Перемещаем файл                                                                                                                                                  | #
                        with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tСоздаем копию {vFilePreparedPath} в --> {vFileRawPath}", file=f) # Лог (создание копии)                                            | #
                    elif vFileOldMTime > vFileNewMTime: # Если старый файл новее нового, то копируем новый                                                                                                                              | #
                        shutil.move(vFileRawPath, vFilePreparedPath) # Перемещаем файл                                                                                                                                                  | #
                        with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\tЗаменяем {vFileRawPath} этим --> {vFilePreparedPath}, т.к. новый старее старого файла", file=f) # Лог (создание копии старого файла) | #
                    # ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- #
                else: # ...иначе перемещаем                                                                                                                                                                                               #
                    shutil.move(vFileRawPath, vFilePreparedPath) # Перемещаем файл                                                                                                                                                        #
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tПеремещаем {vFilePreparedPath} --> {vFileRawPath}", file=f) # Лог ("перенос")                                                            #
                # =========================================================================================================================================================================================================================
        else: # Все что не связано с DICOM
            fTrash("Global")
        # ***************************************************************************************************************************************************************************************************************************
    # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

    ##### Перебор папок и файлов ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
    vDirLetterNum = 0 # Счет папок-букв
    for vDirLetter in Path(vPathRoot).iterdir():     # Получить список букв
        if str(PurePath(vDirLetter).name)[0] == "_": # "Код" в имени для исключения папок лога и мусора
            with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \tПропускаем {vDirLetter}", file=f) # Лог (пропуск буквы)
            continue
        else:
            vDirLetterNum += 1                       # Инкремент счетчика папок-букв
        print(f"{vDirLetterNum}) \u001b[33;1m{PurePath(vDirLetter).name}\033[0m   {datetime.datetime.now()}") # Принт вывода буквы
        with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   {PurePath(vDirLetter).name}", file=f) # Лог (буква)
        vDirFIONum = 0                               # Счет папок-ФИО
        for vDirFIO in Path(vDirLetter).iterdir():   # Получить список пациентов
            vDirFIONum += 1                          # Инкремент счетчика папок-ФИО
            print(f"\t{vDirFIONum}) \u001b[34;1m{PurePath(vDirFIO).name}\033[0m   {datetime.datetime.now()}") # Принт вывода ФИО
            with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t{PurePath(vDirFIO).name}", file=f) # Лог (ФИО)
            vRawNum = 0                              # Счет файлов
            for vRaw in Path(vDirFIO).iterdir():     # Список всех папок (и файлов в папке ФИО) внутри пациента (папка ФИО)
                if str(PurePath(vRaw).name)[0] == "_": # "Код" в имени для исключения уже проверенных папок
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tПропускаем {vRaw}", file=f) # Лог (пропуск файла/папки)
                    continue
                ##### Перебор всех папок в ФИО =======================================================================================================================================
                # Статус обработанных файлов в папке ФИО ---------------------------------------------------------------------------------------------------                         #
                def fStatus(): #                                                                                                                           |                         #
                    sys.stdout.write(f"\r\t\t\u001b[32;1mОбработано файлов [{vRawNum: <4}] \u001b[35;1m {datetime.datetime.now()}\033[0m") # Вывод статуса |                         #
                    sys.stdout.flush() # Обновление отображения                                                                                            |                         #
                # ------------------------------------------------------------------------------------------------------------------------------------------                         #
                if vRaw.is_dir(): # Если папка                                                                                                                                       #
                    for vDirRoot, vDirs, vFiles in Path(vRaw).walk(): # Список для обработки и поиска ДИКОМов (Dirs не нужен в коде, пока оставил)                                   #
                        if vFiles: # Если есть файлы, ...                                                                                                                            #
                            with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tЕсть файлы в {vDirRoot} ({len(vFiles)})", file=f) # Лог (количество файлов) #
                            for vFile in vFiles:    # Перебор файлов в папке                                                                                                         #
                                vFileRawPath = PurePath(vDirRoot).joinpath(vFile) # Сбор пути                                                                                        #
                                fDICM(vFileRawPath) # Вызов главной функции для папки                                                                                                #
                                vRawNum += 1        # Инкремент счетчика файлов                                                                                                      #
                                fStatus()           # Отображение выполнения работы (подсчет файлов и времен)                                                                        #
                else:            # Если файл (не папка)                                                                                                                              #
                    fDICM(vRaw)  # Вызов главной функции для файла                                                                                                                   #
                    vRawNum += 1 # Инкремент счетчика файлов                                                                                                                         #
                    fStatus()    # Отображение выполнения работы (подсчет файлов и времен)                                                                                           #
                # ====================================================================================================================================================================
            print() # Всавка пустой строки для красоты

            ##### Перемещение для локальной корзины с проверкой на перезапись одноименного файла ========================================================================================================
            def fMoveTrashOut(vFileTrashFrom, vFileTrashTo):                                                                                                                                            #
                vFileTrashFromCopyNum = 0                      # Суффикс копии                                                                                                                          #
                vFileTrashName = PurePath(vFileTrashFrom).name # Имя файла                                                                                                                              #
                vFileTrashTo = PurePath(vFileTrashTo).joinpath(vFileTrashName) # Сборка имени файла для перемещения                                                                                     #
                while Path(vFileTrashTo).exists(follow_symlinks=False):        # !!! Определение суффикса для одноименного файла (нет проверки на идентичность файлов в мусоре - могут появиться дубли) #
                    vFileTrashFromCopyNum += 1                     # Инкремент для перемещаемого файла                                                                                                  #
                    vFileTrashStem = PurePath(vFileTrashFrom).stem # Имя файла без расширения                                                                                                           #
                    vFileTrashFromSuffix = PurePath(vFileTrashFrom).suffix # Расширение файла                                                                                                           #
                    vFileTrashTo = PurePath(vFileTrashTo).parent.joinpath(f"{vFileTrashStem} [{vFileTrashFromCopyNum}]{vFileTrashFromSuffix}") # Название одноименного файла                            #
                shutil.move(vFileTrashFrom, vFileTrashTo) # Перемещаем файл из локальной корзины в исследование с нужной датой                                                                          #
            # ===========================================================================================================================================================================================

            ##### Перемещение из локальной корзины: ======================================================================================================================================================================
            vTrashLocalPath = Path(vDirFIO).joinpath("_TrashLocal") # Путь локальной корзины в папке ФИО                                                                                                                 #
            if Path(vTrashLocalPath).exists(follow_symlinks=False): # Если лок. папка существует, ...                                                                                                                    #
                for vTrashLocalItem in vTrashLocalPath.iterdir():   # ..., то берем файл из лок. корзины                                                                                                                 #
                    vFileMoveStatus = 0                             # Статус наличия файлов в лок. корзине, которые не смогли обработать и переместить                                                                   #
                    for vDirFIOStudy in Path(vDirFIO).iterdir():    # Ныряем - папка Исследование из папки ФИО                                                                                                           #
                        if str(PurePath(vDirFIOStudy).name)[0] == "_": # Если не лок. корзина или перебранная папка                                                                                                      #
                            for vDirFIOSeries in Path(vDirFIOStudy).iterdir(): # Еще глубже - серия                                                                                                                      #
                                for vFileInstance in Path(vDirFIOSeries).iterdir(): # Еще! - экземпляры                                                                                                                  #
                                    vDICOMReadTrash = pydicom.dcmread(vTrashLocalItem) # Читаем содержимое DICOM-файла                                                                                                   #
                                    vTrashLocalItemUID = fDICOMRead(vDICOMReadTrash, 0x0020, 0x000D, vTemplateDICMErrUID) # UID файла в лок. корзине                                                                     #
                                    vDICOMReadInstance = pydicom.dcmread(vFileInstance) # Читаем содержимое DICOM-файла                                                                                                  #
                                    vFileInstanceUID = fDICOMRead(vDICOMReadInstance, 0x0020, 0x000D, vTemplateDICMErrUID) # UID файлв в отработанной папке                                                              #
                                    if vTrashLocalItemUID == vFileInstanceUID: # Если UID файла из лок. корзины = первому файлв в папке Исследование > Серия, ...                                                        #
                                        fMoveTrashOut(vTrashLocalItem, vDirFIOStudy) # ..., то перемещаем                                                                                                                #
                                        with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tПеремещение из локальной корзины {vTrashLocalItem} --> {vDirFIOStudy}", file=f) # Лог (перемещение) #
                                        vFileMoveStatus = 1 # Файл успешно перемещен                                                                                                                                     #
                                    break                                                                                                                                                                                #
                                break                                                                                                                                                                                    #
                        if vFileMoveStatus == 1: # Если файл успешно перемещен                                                                                                                                           #
                            break                                                                                                                                                                                        #
                    if vFileMoveStatus == 0: # !!! Если файл не перемещен из лок. корзины, то нужно обработать                                                                                                           #
                        with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\t<!!!> Файл {vTrashLocalItem} не перемещен из локальной корзины", file=f) # Лог (не перемещение)                     #
                if not any(vTrashLocalPath.iterdir()): # Если файлов нет в лок. корзине                                                                                                                                  #
                    print(f"\t\t\u001b[31;1mУдаляем папку TrashLocal: \033[0m {vTrashLocalPath}") # Принт (удаляем лок. корзину)                                                                                         #
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tУдаляем папку TrashLocal: {vTrashLocalPath}", file=f) # Лог (удаляем лок. корзину)                                      #
                    shutil.rmtree(vTrashLocalPath, ignore_errors=True) # Удаляем лок. корзину                                                                                                                            #
                else: # !!! Если остались файлы, то нужно обработать                                                                                                                                                     #
                    print(f"\t\t\u001b[31;1mПапка TrashLocal не пуста !!!: \033[0m {vTrashLocalPath}") # Принт (папка TrashLocal не пуста)                                                                               #
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\t<!!!> Папка TrashLocal не пуста: {vTrashLocalPath}", file=f) # Лог (папка TrashLocal не пуста)                          #
            # ============================================================================================================================================================================================================

            ##### Удаление в папке ФИО ненужного: =====================================================================================================================
            vDelSum = 0 # Подсчет удаленных объектов                                                                                                                  #
            for vDel in Path(vDirFIO).iterdir():       # Список всего в папке ФИО                                                                                     #
                if str(PurePath(vDel).name)[0] == "_": # Пропуск помеченных папок                                                                                     #
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tПропускаем {vDel}", file=f) # Лог ("пропуск")                        #
                    continue                                                                                                                                          #
                else:                                                                                                                                                 #
                    with open(vFileLog, "a") as f: print(f"{datetime.datetime.now()}   |   \t\t\tУдалить {vDel}", file=f) # Лог (что будет удалено - больше не нужно) #
                    if Path(vDel).is_file(): # !!! файлов (ПЕРЕБРАТЬ, Т.К. ФАЙЛОВ БОЛЬШЕ НЕ ДОЛЖНО БЫТЬ)                                                              #
                        vDelSum += 1                                                                                                                                  #
                        Path(vDel).unlink(missing_ok=True) # Удалить файл                                                                                             #
                    else: # папок                                                                                                                                     #
                        print(f"\t\t\u001b[31;1mУдаляем папку: \033[0m {vDel}") # Принт (удаляем папку)                                                               #
                        shutil.rmtree(PurePath(vDel), ignore_errors=True) # Удаляем папку                                                                             #
            if vDelSum > 0: # Если файлов больше 0 удалено (неактально)                                                                                               #
                print(f"\t\t\u001b[31;1mУдалить файлов\033[0m [{vDelSum}] в корне этой папки") # Принт для итогов удаления                                            #
            # =========================================================================================================================================================
    # +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

    ##### ===========Сигнал об окончании===================================================================================================
    vTime2 = datetime.datetime.now() # Конец выполнения скрипта                                                                           #
    print(f"\u001b[35;1m\n{vTime2}---КОНЕЦ---\033[0m за \u001b[33;1m{(vTime2 - vTime1)}\033[0m") # Заголовок и подсчет времени выполнения #
    # Вывести звук окончания скрипта -------                                                                                              #
    import winsound # библиотека для звука |                                                                                              #
    duration1 = 200  # milliseconds        |                                                                                              #
    duration2 = 175  # milliseconds        |                                                                                              #
    duration3 = 150  # milliseconds        |                                                                                              #
    freq = 6000  # Hz                      |                                                                                              #
    winsound.Beep(freq, duration1) # звук  |                                                                                              #
    winsound.Beep(freq, duration2) # звук  |                                                                                              #
    winsound.Beep(freq, duration3) # звук  |                                                                                              #
    # --------------------------------------                                                                                              #
    # =====================================================================================================================================

#def fLog(AEvent, ALevel):


def ffMain():
    srcPath = r'D:\~TMP\SRC'
    dstPath = r'D:\~TMP\CAMI'
    srcGen = os.walk(srcPath)
    for srcRoot, srcDirs, srcFiles in srcGen:
        dstRoot, dstDirs, dstFiles = next(os.walk(dstPath + srcRoot[len(srcPath):]))
        for srcDir in srcDirs:
            if srcDir in dstDirs:
                dstDirs.remove(srcDir)
            else:
                try:
                    os.mkdir(os.path.join(dstRoot, srcDir))
                except:
                    input('Don\'t make directory')
        for srcFile in srcFiles:
            if srcFile in dstFiles:
                dstFiles.remove(srcFile)
            else:
                try:
                    shutil.copy2(os.path.join(srcRoot, srcFile), dstRoot)
                except:
                    input('Don\'t copy file')


##### Подключение и "запуск" срипта =========================================================================
server_ip = "192.168.1.40"
share_name = "cami"
username = "cami"
password = "iClZZSn7bW4EQhU6"
vNetworkPath = fr"\\{server_ip}\{share_name}"

# Подключаемся к сетевой папке с помощью команды net use ------------------------------------------         #
# try: # Пробуем подключться                                                                                  #
#     command = f"net use L: {vNetworkPath} /user:{username} {password}" # Выполняем команду подключения         #
#     subprocess.run(command, shell=True, check=True)                                                         #
#     print(f"\u001b[35;1m--- Успешно подключено к {vNetworkPath} ---\033[0m")                                #
# except subprocess.CalledProcessError as e: # Если не смогли                                                 #
#     print(f"\u001b[35;1m--- Ошибка подключения: {e} ---\033[0m")                                            #
# finally: # И закрываем всё                                                                                  #
#     try: # Отключаемся от сетевого ресурса                                                                  #
#         command = f'net use {vNetworkPath} /delete' #                                                       #
#         subprocess.run(command, shell=True, check=True) #                                                   #
#         print(f"\u001b[35;1m--- Отключено от {vNetworkPath}---\033[0m")                                     #
#     except subprocess.CalledProcessError as e:                                                              #
#         print(f"\u001b[35;1m---Ошибка при отключении: {e}---\033[0m")                                       #
# fTest()
fMain()                                                                                                     #
input('press Enter to exit')  #!!! Раскомментировать, чтобы не закрывалось окно скрипта по его выполнению #
# ===========================================================================================================