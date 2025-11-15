import os
import shutil
import hashlib

# Расчёт хэша файла
def fFileHash(filepath):
    hash_object = hashlib.sha256()
    with open(filepath, 'rb') as file:
        while chunk := file.read(8192):
            hash_object.update(chunk)
    return hash_object.hexdigest()

def fSync(srcPath, dstPath):
    # Перебор подпапок Буквенных папок
    for srcRoot, srcDirs, srcFiles in os.walk(srcPath):
        # Собираем путь до папки в месте назначения, которую будем синхронизировать
        dstDir = os.path.join(dstPath, srcRoot[len(srcPath)+1:])
        # Если такого пути нет, то берём следующий (возможно он исключён из синхронизации)
        dstRoot, dstDirs, dstFiles = next(os.walk(dstDir))
        # Создаём папки в месте назначения
        for srcDir in srcDirs:
            #if srcDir in excludeDirs: continue
            if srcDir in dstDirs:
                dstDirs.remove(srcDir)
            else:
                try:
                    os.mkdir(os.path.join(dstRoot, srcDir))
                except:
                    print('Don\'t make directory')
        # Копируем файлы в место назначения
        for srcFile in srcFiles:
            if srcFile in dstFiles:
                dstFiles.remove(srcFile)
            else:
                try:
                    shutil.copy2(os.path.join(srcRoot, srcFile), dstRoot)
                except:
                    print('Don\'t copy file')


