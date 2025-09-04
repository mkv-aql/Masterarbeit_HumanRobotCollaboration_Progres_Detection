@echo off
setlocal EnableDelayedExpansion

set LIM=10
set DENS=20

if not exist .\document.pdf (
	echo please copy your PDF file as document.pdf in this directory:
	echo "%cd%"
	goto eof
)

set gs=..\compressor\gs\bin\gswin64c.exe
set cvt=..\..\compressor\im\convert.exe
set mog=..\..\compressor\im\mogrify.exe
set cmp=..\compressor\im\compare.exe
set assets=..\compressor\assets
set reportfile=report.htm

set NOWSTR=%date:~-4,4%%date:~-7,2%%date:~-10,2%-%time:~0,2%%time:~3,2%
echo placing compressed pdf and report in directory %NOWSTR%
mkdir %NOWSTR%
cd %NOWSTR%
mkdir report


type %assets%\report_template_hdr > %reportfile%


for /f "tokens=*" %%a in ('%gs% -q -dNODISPLAY -c "(../document.pdf) (r) file runpdfbegin pdfpagecount = quit"') do set NUMPAGES=%%a
echo document has %NUMPAGES% pages; converting to prepress quality and embedding fonts
%gs% -dNOPAUSE -dBATCH -dSAFER -dNumRenderingThreads=4 -dNOGC -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress -dEmbedAllFonts=true -dSubsetFonts=true -dDownsampleColorImages -dDownsampleGrayImages -dDownsampleMonoImages -sOutputFile=compressed.pdf ..\document.pdf 1>gs.log 2>&1
if not %errorlevel%==0 (
	echo ghostscript failed! you find the log as "gs.log" in:
	echo ^</p^> >>%reportfile%
	call :reportgslog
	echo ^</body^>^</html^> >>%reportfile%
	goto :end
)


echo converting pdf to images for visual comparison
cd report
%cvt% -density %DENS% ..\..\document.pdf og.bmp
%cvt% -density %DENS% ..\compressed.pdf cmp.bmp
cd ..


echo comparing files and generating report
call :setsize ../document.pdf
set /a OGSIZE=%size%/1000
call :setsize compressed.pdf
set /a CMPSIZE=%size%/1000

(
echo Original size: %OGSIZE%kB
echo ^<br^>
echo Compressed size: %CMPSIZE%kB
echo ^</p^>
)>>%reportfile%

for /f "tokens=*" %%a in ('findstr /M /L /I "error" gs.log') do set GSERR=%%a
if %GSERR%==gs.log (
	echo ghostscript ran but generated errors! will add ghostscript log to report!
	call :reportgslog
)


type %assets%\report_template_tblhdr >> %reportfile%

echo comparing...
set /a NUMZIDX=%NUMPAGES%-1
for /L %%N in (0, 1, %NUMZIDX%) do call :compare %%N

type %assets%\report_template_end >> %reportfile%

cd report
%mog% -quiet -format jpg *.bmp
del /Q *.bmp
cd ..

start %reportfile%

cd ..

echo finished. review console or press key to exit
pause
goto :eof





:reportgslog
type %assets%\report_template_log >> %reportfile%
for /f "tokens=*" %%a in (gs.log) do echo %%a^<br^>>>%reportfile%
echo ^</div^>>>%reportfile%
goto :eof

:compare
set IDX=%~n1
for /f "tokens=*" %%a in ('%cmp% -metric AE -fuzz 35%% report/og-%IDX%.bmp report/cmp-%IDX%.bmp report/diff-%IDX%.bmp 2^>^&1') do set DIFF=%%a
	if %DIFF% GTR %LIM% (
		set /a PAGENUM=%IDX%+1
		(
		echo ^<tr^>
		echo 	^<td^>p.!PAGENUM!^</td^>
		echo 	^<td^>%DIFF%px^</td^>
		echo 	^<td^>^<img src="report/og-%IDX%.jpg"^>^</td^>
		echo 	^<td^>^<img src="report/cmp-%IDX%.jpg"^>^</td^>
		echo 	^<td^>^<img src="report/diff-%IDX%.jpg"^>^</td^>
		echo ^</tr^>
		)>>%reportfile%
	) else (
		del report\*-%IDX%.bmp
	)
)
goto :eof


:setsize
set size=%~z1
goto :eof
