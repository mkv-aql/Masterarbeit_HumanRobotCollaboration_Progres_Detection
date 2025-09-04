@echo off

cd compressor
mkdir tmp
cd tmp

echo #################################################
echo # we are using a bundled version of aria2
echo # aria will upgrade itself after downloading 7z
echo #################################################
echo #################################################
echo # getting a copy of 7z to extract archives...
echo #################################################
..\aria2\aria2c.exe https://www.7-zip.org/a/7zr.exe
..\aria2\aria2c.exe https://www.7-zip.org/download.html -o 7z_rel
powershell -Command "$latest = Select-String -Path 7z_rel -Pattern '7z[0-9]*-extra.7z' -AllMatches | Foreach-Object { $_.Matches } | Foreach-Object { $_.Value } | Sort-Object -Unique -Descending | Select-Object -First 1; 'https://www.7-zip.org/a/'+$latest | Out-File -Encoding 'ASCII' 7z_dl"
..\aria2\aria2c.exe -i 7z_dl
7zr.exe e -y -o7z 7z*.7z

echo #################################################
echo # Updating aria itself...
echo #################################################
..\aria2\aria2c.exe https://github.com/aria2/aria2/releases/latest -o aria_rel
powershell -Command "$dlasset = Select-String -Path aria_rel -Pattern '[A-Za-z0-9.\-]*-win-64bit.*zip' -AllMatches | Foreach-Object { $_.Matches } | Foreach-Object { $_.Value } | Sort-Object -Unique -Descending | Select-Object -First 1; $dlrelease = Select-String -Path aria_rel -Pattern 'release-\d+\.\d+\.\d+' -AllMatches | Foreach-Object { $_.Matches } | Foreach-Object { $_.Value } | Sort-Object -Unique -Descending | Select-Object -First 1;'https://github.com/aria2/aria2/releases/download/'+$dlrelease+'/'+$dlasset | Out-File -Encoding 'ASCII' aria_dl"
..\aria2\aria2c.exe -i aria_dl
.\7z\7za.exe e -y -oaria2 aria2*.zip
if not exist aria2\aria2c.exe (
	echo something went wrong and no new version of aria has been fetched! exiting!
	exit
)
move ..\aria2\aria2c.exe ..\aria2\bak_aria2c.exe
move aria2\aria2c.exe ..\aria2\aria2c.exe
del ..\aria2\bak_aria2c.exe
echo #################################################
echo # updated aria. cleaning up first stage.
echo #################################################
rmdir /S /Q aria2
del aria* 7z?*

echo #################################################
echo # Getting ImageMagick...
echo #################################################
..\aria2\aria2c.exe https://www.imagemagick.org/download/binaries/ -o img_rel
powershell -Command "$latest = Select-String -Path img_rel -Pattern 'ImageMagick-[0-9.-]*-portable-Q16-x64.zip' -AllMatches | Foreach-Object { $_.Matches } | Foreach-Object { $_.Value } | Sort-Object -Unique -Descending | Select-Object -First 1; 'https://www.imagemagick.org/download/binaries/'+$latest | Out-File -Encoding 'ASCII' img_dl"
..\aria2\aria2c.exe -i img_dl
.\7z\7za.exe e -y -o../im ImageMagick*.zip
del img* Image*.zip

echo #################################################
echo # Getting Ghostscript...
echo #################################################
..\aria2\aria2c.exe https://www.ghostscript.com/download/gsdnld.html -o gs_rel
powershell -Command "$latest = Select-String -Path gs_rel -Pattern 'gs[0-9]*/gs[0-9]*\w?w64.exe' -AllMatches | Foreach-Object { $_.Matches } | Foreach-Object { $_.Value } | Sort-Object -Unique -Descending | Select-Object -First 1; 'https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/download/'+$latest | Out-File -Encoding 'ASCII' gs_dl"
echo 	out=gs_inst.exe >> gs_dl
..\aria2\aria2c.exe -i gs_dl
start "GhostScript Installer" /B gs_inst.exe /S /D=%cd%\gs
xcopy /E /Y /H /Q gs ..\gs\
xcopy /Y /H /Q ..\gs\bin\gswin64c.exe ..\im\gs.exe
xcopy /Y /H /Q ..\gs\bin\gsdll64.dll ..\im\gsdll64.dll
gs\uninstgs.exe /S
del gs?*

cd ..
rmdir /S /Q tmp
cd ..

echo finished. review console or press key to exit
pause

