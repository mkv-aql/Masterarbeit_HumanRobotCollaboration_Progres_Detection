# PDF compressor

**Compress your pdf-file before submitting for review!**
This tool will resample your raster images to 300dpi, embedd fonts and generate a report on the compressed file for you to review. The resolution is suitable for printing.

## Setup

* run (cmd or double-click) `bootstraptools.cmd` **once** to get all necessary binaries

## Use

* copy your file as `document.pdf` in this directory
* run (cmd or double-click) `compress.cmd`
* find your compressed file as `compressed.pdf`in the directory with current date and time (`yyyymmdd-hhmm`)
* the compression tool will generate a report and automatically open it in your browser! **review this report for errors!**

**Unix users**, install ghostscript and call this on your document (example as `document.pdf`):
```shell
gs -dNOPAUSE -dBATCH -dSAFER -dNumRenderingThreads=4 -dNOGC -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress -dEmbedAllFonts=true -dSubsetFonts=true -dDownsampleColorImages -dDownsampleGrayImages -dDownsampleMonoImages -sOutputFile=compressed.pdf document.pdf
```

## Info
We are providing a bundled copy of [aria2](https://aria2.github.io/) for downloading while setup. aria2 will update itself to the latest version throughout the process.  

Compression ist done with ghostscript. Comparison of original and compressed file is done with imagemagick. 