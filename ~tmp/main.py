########################################################################### !!! - важный комментарий ###########################################################################

import pydicom      # модуль для ДИКОМ
import os           # Для работы с ФС
os.system(r"cls")   # Для расскраски консоли вне IDE
import sqlite3      # Для SQLite
from pathlib import Path, PurePath #новее os
import shutil       # Для копирования
import datetime
import re

from traceback import print_exc
from types import NoneType
import time
import sys

import subprocess

import my_function as my #import my_function


#def fLog(AEvent, ALevel):



def fTest():
    srcPath = r'D:\~TMP\SRC'
    dstPath = r'D:\~TMP\CAMI'
    # перебор буквенных папок
    for dir in Path(srcPath).iterdir():
        os.rename(dir._str, dir._str[:-2]+"2"+dir._str[-1])

def fTest2():
    connection = sqlite3.connect('my_database.db')

    connection.close()
    ww = my.fFileHash(r"D:\~TMP\SRC\А\Аббакумов Р Н\IMG\IM_00000")
    print(ww)
    print(len(ww))


RootDirs_A = list('АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЭЮЯ')
RootDirs_A = list('АБВ') # Временно
excludeDirs = ('~Липовцы', '~TMP', "#recycle", '#')
excludeFiles = ("DICOMDIR")

def fSortFiles():
    os.system('CLS||CLEAR') # Очищаем терминал от предыдущего текста
    srcPath = r'D:\~TMP\SRC'

    # перебор буквенных папок
    for dirA in RootDirs_A:
        srcDirA = os.path.join(srcPath, dirA)
        srcLenDirs = len(PurePath(srcDirA).parts) # Количество папок от корня до буквы (включительно)
        # путь временной папки для отсортированных файлов
        srcTmpFIO = os.path.join(srcDirA, r'_new_FIO')

        # Перебор папок ФИО в букве
        for srcFIO in Path(srcDirA).iterdir(): # srcFIO - srcDir / буква / ФИО  
            patBD = ''
            patSex = ''

            # Перебор всех файлов в подпапках ФИО 

            
            dirFIO = PurePath(srcFIO).parts[-1] # выделяем имя последней директории, т.е. директорию ФИО
            if not os.path.exists(srcTmpFIO):
                os.makedirs(srcTmpFIO)

            #dstFIO = os.path.join(dstPath, dirA, dirFIO)

            for srcRoot, srcDirs, srcFiles in os.walk(srcFIO):
                sortFolders, sortFilesCount = [], [] # переменные нужные для создания нужных папок и нумерации файлов
                sortFolder = ""
                #corresponds = False
                
                for srcFile in srcFiles:
                    #parsePath = PurePath(srcRoot).parts[srcLenDirs:]
                    #name, ext = os.path.splitext(srcFile)
                    if srcFile in excludeFiles: # отправляем в корзину
                        tmp = os.path.join(srcPath, "#", srcFullFile[len(srcPath)+3:])
                        tmp1 = os.path.dirname(tmp)
                        if not os.path.exists(tmp1):
                            os.makedirs(tmp1)
                        shutil.move(srcFullFile, tmp)
                        #os.remove(srcFullFile)
                        continue

                    srcFullFile = os.path.join(srcRoot, srcFile)
                    try: # Парсим в DICOM
                        dcmFile = pydicom.dcmread(srcFullFile)
                    except: # отправляем в корзину
                        tmp = os.path.join(srcPath, "#", srcFullFile[len(srcPath)+3:])
                        tmp1 = os.path.dirname(tmp)
                        if not os.path.exists(tmp1):
                            os.makedirs(tmp1)
                        shutil.move(srcFullFile, tmp)
                        #os.remove(srcFullFile)
                        continue
                    
                    # форматирование даты рождения
                    if patBD == '':
                        tmp = dcmFile.PatientBirthDate
                        patBD = f"{tmp[:4]}.{tmp[4:6]}.{tmp[6:]}"
                    # форматирование даты снимков
                    tmp = dcmFile.ContentDate
                    patCD = f"{tmp[:4]}.{tmp[4:6]}.{tmp[6:]}"
                    # форматирование пол
                    if patSex == '':
                        if dcmFile.PatientSex == "F":
                            patSex = "Ж"
                        elif dcmFile.PatientSex == "M":
                            patSex = "М"
                        else:
                            patSex = ""
                    # форматирование тип снимков (SeriesDescription)
                    patSerDesc = dcmFile.SeriesDescription
                    if patSerDesc == '':
                        patSerDesc = '-'

                    # Собираем путь папки назначения
                    #sortDir2 = os.path.join(f"({patSex}, {patBD})", patSD, dcmFile.StudyID, dcmFile.SeriesDescription)
                    sortFullTmpDir = os.path.join(srcTmpFIO, patCD, dcmFile.StudyID, patSerDesc)
                    sortFullDir = os.path.join(srcPath, dirA, f"{dirFIO} ({patSex}, {patBD})", patCD, dcmFile.StudyID, patSerDesc)
                    #sortFullFile = os.path.join(sortFullDir, srcFile)
                    if srcRoot == sortFullDir:
                        qqq = ''
                        print(srcFullFile)
                    else: # файл не сортирован
                        if not sortFullTmpDir in sortFolders: # если папки нет, то создаём её и добавляем счётчик файлов
                            if not os.path.exists(sortFullTmpDir):
                                os.makedirs(sortFullTmpDir) # !!! сделать исключение
                                sortFolders += [sortFullTmpDir]
                                sortFilesCount += [1]
                        try:
                            i = sortFolders.index(sortFullTmpDir)
                            # папка назначения создана/имеется, копируем файл
                            tmp = f"0000{sortFilesCount[i]}"[-5:]
                            shutil.move(os.path.join(srcRoot, srcFile), os.path.join(sortFullTmpDir, f"IMG_{tmp}.dcm"))
                            #os.remove(os.path.join(srcRoot, srcFile))
                            sortFilesCount[i] += 1
                        except:
                            qqq = ""

            shutil.rmtree(os.path.join(srcPath, dirA, dirFIO))
            os.rename(srcTmpFIO, os.path.join(srcPath, dirA, f"{dirFIO} ({patSex}, {patBD})"))


def fMain():
    os.system('CLS||CLEAR') # Очищаем терминал от предыдущего текста
    srcPath = r'D:\~TMP\SRC'
    dstPath = r'D:\~TMP\CAMI'

    # перебор буквенных папок
    for dirA in RootDirs_A:
        srcDirA = os.path.join(srcPath, dirA)
        srcLenDirs = len(PurePath(srcDirA).parts) # Количество папок от корня до буквы (включительно)

        dstDirA = os.path.join(dstPath, dirA)
        if not os.path.exists(dstDirA): #создаём в назначении папку-букву
            os.mkdir(dstDirA)

        # Перебор папок ФИО в букве
        for srcFIO in Path(srcDirA).iterdir(): # srcFIO - srcDir / буква / ФИО  
            # Перебор всех файлов в подпапках ФИО 
            #srcStuct, dstStruct = [], []
            dirFIO = PurePath(srcFIO).parts[-1] # выделяем имя последней директории, т.е. директорию ФИО

            dstFIO = os.path.join(dstPath, str(srcFIO)[len(srcPath)+1:])
            #dstFIO = os.path.join(dstPath, dirA, dirFIO)

            for srcRoot, srcDirs, srcFiles in os.walk(srcFIO):
                dstFolders, dstFilesCount = [], [] # переменные нужные для создания нужных папок и нумерации файлов
                dstFolder = ""
                corresponds = False
                
                for srcFile in srcFiles:

                    parsePath = PurePath(srcRoot).parts[srcLenDirs:]
                    #name, ext = os.path.splitext(srcFile)

                    if bool(re.search(r"IMG_\d{5}.dcm", srcFile)):
                    #    if srcFile == "IMG_00001.dcm":
                            # 
                        parsePath = 1
                    else:
                        #
                        parsePath = 1


                    srcFullFile = os.path.join(srcRoot, srcFile)
                    try: # Парсим в DICOM
                        dcmFile = pydicom.dcmread(srcFullFile)
                    except: # отправляем в корзину с пометкой
                        continue
                    
                    # форматирование даты рождения
                    tmp = dcmFile.PatientBirthDate
                    patBD = f"{tmp[:4]}.{tmp[4:6]}.{tmp[6:]}"
                    # форматирование даты снимков
                    tmp = dcmFile.SeriesDate
                    patSD = f"{tmp[:4]}.{tmp[4:6]}.{tmp[6:]}"
                    # форматирование пол
                    if dcmFile.PatientSex == "F":
                        patSex = "Ж"
                    elif dcmFile.PatientSex == "M":
                        patSex = "М"
                    else:
                        patSex = ""



                    print(dcmFile.PatientName) # 
                    print(patBD) # 
                    print(patSex) # 

                    print(patSD) # Дата снимка
                    print(dcmFile.Modality) # CT
                    print(dcmFile.SeriesDescription) # CHEST
                    print(dcmFile.StudyID) # Уникальный (?) номер исследования

                    #print(f"{dirFIO} ({patSex}, {patBD})")
                    #print(re.search(r'\([ЖМ], \d{4}\.\d{2}\.\d{2}\)', f"{dirFIO} ({patSex}, {patBD})"))
                    #print(bool(re.search(r'\([ЖМ],, \d{4}\.\d{2}\.\d{2}\)', f"{dirFIO} ({patSex}, {patBD})")))

                    # Собираем путь папки назначения
                    dstDir2 = os.path.join(f"({patSex}, {patBD})", patSD, dcmFile.StudyID, dcmFile.SeriesDescription)
                    dstFullDir = f"{dstFIO} {dstDir2}"
                    dstFullFile = os.path.join(dstFullDir, srcFile)
                    if srcFullFile == dstFullFile:
                        print(srcFullFile)
                    if not dstFolder in dstFolders: # если папки нет, то создаём её и добавляем счётчик файлов
                        if not os.path.exists(dstFolder):
                            os.makedirs(dstFolder) # !!! сделать исключение
                            dstFolders += [dstFolder]
                            dstFilesCount += [1]
                    
                    try:
                        i = dstFolders.index(dstFolder)
                        # папка назначения создана/имеется, копируем файл
                        tmp = f"0000{dstFilesCount[i]}"[-5:]
                        shutil.copy2(os.path.join(srcRoot, srcFile), os.path.join(dstFolder, f"IMG_{tmp}.dcm"))
                        dstFilesCount[i] += 1
                    except:
                        patSex = ""

                    patSex = ""



    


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
#fTest()
fSortFiles()                                                                                                     #
input('press Enter to exit')  #!!! Раскомментировать, чтобы не закрывалось окно скрипта по его выполнению #
# ===========================================================================================================


# src... - source, источник, названия путей начиная с корневой папки
# dst... - destination, назначение, названия путей начиная с корневой папки (аналогично src...)
# ------
# srcPath - Корневой каталог источника
# srcFIO - полный путь с директорией ФИО (начальное название)
# 
# dir... - начинаются одиночные названия папок
# ------
# dirA - директория-буква
# dirFIO - директория ФИО. Начальное название
# dirFIO_ - директория ФИО + дополнение к нему: (пол, ДР)
# dirSerDate - SeriesDate, директория-дата снимка
# dirStID - StudyID, номер исследования
# dirSedDesc - SeriesDescription, тип исследования (CHEST, std, LUNG, ...)
# 
# 
