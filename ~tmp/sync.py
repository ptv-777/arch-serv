import os
import subprocess
import shutil

countFiles = 0
countDirs = 0
# Папки, которые надо исключить из обработки на любом уровне обработки
excludeDir = ('#', '~Липовцы', '#recycle')

# Полная синхронизация. Зеркалит SRC в DST (добавляет новое и удалят отсутствующее)
def SyncSRCtoDST(srcPath, dstPath):
    global countFiles
    global countDirs
    # Добавить файлы-исключения (с удалением? без?)
    srcRoot, srcDirs, srcFiles = next(os.walk(srcPath))
    dstRoot, dstDirs, dstFiles = next(os.walk(dstPath))
    # папки-исключения
    for srcDir in srcDirs:
        if srcDir in excludeDir:
            srcDirs.remove(srcDir)
    for dstDir in dstDirs:
        if dstDir in excludeDir:
            dstDirs.remove(dstDir)

    # Создаём в DST недостающие пустые папки, которые имеются в SRC. Попутно собираем инфу об отсутствующих в SRC
    for srcDir in srcDirs:
        if srcDir in dstDirs:
            dstDirs.remove(srcDir)
        else:
            os.mkdir(os.path.join(dstRoot, srcDir))
            countDirs += 1
            # shutil.copytree(_src, _dst)  можно попробовать копировать сразу дерево

    # Удаляем из DST отсутствующие в SRC
    for dstDir in dstDirs:     
        shutil.rmtree(os.path.join(dstRoot, dstDir))
        countDirs =+ 1

    # Копирование файлов из SRC в DST
    for srcFile in srcFiles:
        if srcFile in dstFiles:
            dstFiles.remove(srcFile)
        else:
            shutil.copy2(os.path.join(srcRoot, srcFile), os.path.join(dstRoot, srcFile))
            countFiles += 1

    # Удаление файлов из DST отсутствующие в SRC    
    for dstFile in dstFiles:
        os.remove(os.path.join(dstRoot, dstFile))
        countFiles += 1

    for dir in srcDirs:
        SyncSRCtoDST(os.path.join(srcPath, dir), os.path.join(dstPath, dir))

# Синхронизирует по максимуму: не удаляет файлы и добавляет отсутствующие SRC <-> DST. Сравнивает только по наличию.
def SyncMax(srcPath, dstPath):
    global countFiles
    global countDirs
    # Добавить файлы-исключения (с удалением? без?)
    srcRoot, srcDirs, srcFiles = next(os.walk(srcPath))
    dstRoot, dstDirs, dstFiles = next(os.walk(dstPath))
    # папки-исключения
    for srcDir in srcDirs:
        if srcDir in excludeDir:
            srcDirs.remove(srcDir)
    for dstDir in dstDirs:
        if dstDir in excludeDir:
            dstDirs.remove(dstDir)

    # Создаём в DST недостающие пустые папки, которые имеются в SRC. Попутно собираем инфу о недостающих в SRC
    for srcDir in srcDirs:

        if srcDir in dstDirs:
            dstDirs.remove(srcDir)
        else:
            os.mkdir(os.path.join(dstRoot, srcDir))
            countDirs += 1
            # shutil.copytree(_src, _dst)  можно попробовать копировать сразу дерево

    # Создаём в SRC недостающие пустые папки, которые есть в DST
    for dstDir in dstDirs:
        
        os.mkdir(os.path.join(srcRoot, dstDir))
        countDirs =+ 1
        # shutil.copytree(_src, _dst)  можно попробовать копировать сразу дерево

    # Копирование файлов из SRC в DST
    for srcFile in srcFiles:
        if srcFile in dstFiles:
            dstFiles.remove(srcFile)
        else:
            shutil.copy2(os.path.join(srcRoot, srcFile), os.path.join(dstRoot, srcFile))
            countFiles += 1

    # Копирование файлов из DST в SRC    
    for dstFile in dstFiles:
        shutil.copy2(os.path.join(dstRoot, dstFile), os.path.join(srcRoot, dstFile))
        countFiles += 1

    for dir in srcDirs + dstDirs:
        SyncMax(os.path.join(srcPath, dir), os.path.join(dstPath, dir))



SyncSRCtoDST(r'D:\~TMP\sync\src', r'D:\~TMP\sync\dst')

print(f"Всего файлов скопировано: {countFiles}")
print(f"Всего директорий создано: {countDirs}")


server_ip = "192.168.1.40"
share_name = "cami"
username = "cami"
password = "iClZZSn7bW4EQhU6"
vNetworkPath = fr"\\{server_ip}\{share_name}"
try:
    command = f"net use L: {vNetworkPath} /user:{username} {password}"
    subprocess.run(command, shell=True, check=True)
    print(f"\u001b[35;1m--- Успешно подключено к {vNetworkPath} ---\033[0m")
except subprocess.CalledProcessError as e:
    print(f"\u001b[35;1m--- Ошибка подключения: {e} ---\033[0m")
finally:    
    try:
        for d in list(""):
            SyncMax(os.path.join(r'L:', d), os.path.join(r'F:\CAMI', d))

        command = f'net use L: /delete'
        subprocess.run(command, shell=True, check=True)
        print(f"\u001b[35;1m--- Отключено от {vNetworkPath}---\033[0m")
    except subprocess.CalledProcessError as e:
        print(f"\u001b[35;1m---Ошибка при отключении: {e}---\033[0m")


input('press Enter to exit')
