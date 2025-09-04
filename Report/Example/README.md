![GitLab-CI build badge](https://collaborating.tuhh.de/ifpt/ifpt_latex_template/badges/master/pipeline.svg)  
# IFPT template
Latest compiled `*.pdf` (using *TeX Live*) can be found here: [`template.pdf`](https://collaborating.tuhh.de/ifpt/ifpt_latex_template/-/jobs/artifacts/master/raw/template.pdf?job=texlive) *(expires 10 years after last build)*

## Usage
**all your work happens in the `/content` directory!**

* put in your details in /content/details.tex
* put your bibliography in `/content/bib` as `bibliography.bib`. If it is generated automatically, you can rename it to `bibliography_final.bib` to factor in your final manual adjustments.
* put graphics in `/content/images` it is the default search path for graphics, **no need to type out `/content/images` for all graphics.**
* if you have a written definition of your problem as `.pdf`, put it as `content/Aufgabenstellung.pdf` - it will be included automagically.
* manage your abbrevations and math sysmbols in `/content/abk.tex`
* setup the required "list of ..." in `/content/verzeichnisse.tex`
* manage the appendix in `/content/anhang.tex`
* ignore latex errors regarding missing bibliography files (bibliography.bib and bibliography_final.bib)
* add your required packages in `/content/packages.tex`
* finally, write your thesis in `/content/document.tex`

## Notes

**If your pdf-file is especially large, compress it before submitting for review!**

A tool for pdf compression is provided in `pdfcompressor` (Windows only!). The tool will resample your raster Images to 300dpi, embedd fonts and generate a report on the performed compression; the resolution is suitable for printing.

##### Setup

* run (cmd or double-click) `bootstraptools.cmd` **once** to get all necessary binaries

##### Use

* copy your file as `document.pdf` into the folder `pdfcompressor`
* run (cmd or double-click) `compress.cmd`
* find your compressed file as `compressed.pdf`in the directory with current date and time (`pdfcompressor/yyyymmdd-hhmm`)
* the compression tool will generate a report and automatically open it in your browser! **review this report for errors!**

Unix users, install ghostscript and call this on your document (example as `document.pdf`):
```
gs -dNOPAUSE -dBATCH -dSAFER -dNumRenderingThreads=4 -dNOGC -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress -dEmbedAllFonts=true -dSubsetFonts=true -dDownsampleColorImages -dDownsampleGrayImages -dDownsampleMonoImages -sOutputFile=compressed.pdf document.pdf
```