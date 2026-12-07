# Quarto Flipbook

[Open the R and Python examples](https://jkunst.com/quarto-flipbook/)

**Gina Reynolds (@EvaMaeRey) created the flipbook teaching approach and the original [flipbookr](https://github.com/EvaMaeRey/flipbookr) package for xaringan.** Her [introduction to flipbooks](https://evamaerey.github.io/flipbooks/about) explains how keeping successive states aligned helps readers follow a pipeline. This independent draft applies her teaching design to a single Quarto Reveal.js slide.

[Kieran Healy’s Quarto adaptation](https://github.com/kjhealy/flipbookr/tree/quarto) and Joshua Kunst’s [course helper](https://github.com/jbkunst/shiny-visualizacion-de-datos-con-R/blob/ef9e8c2/2026/R/flipbook.R) provided the starting point. The two code windows use [Emil Hvitfeldt’s Codewindow](https://github.com/EmilHvitfeldt/quarto-revealjs-codewindow), including the [version used in the workshop](https://github.com/jbkunst/shiny-chat-patterns/tree/0a7a588f6694d2ac424b8cfc338aa8d380308771/slides/_extensions/emilhvitfeldt/codewindow).

## Run the examples

From the unpacked directory, with Quarto installed:

```sh
quarto preview example.qmd
```

Both languages run in one Reveal.js deck. The examples use knitr, rmarkdown, htmltools, jsonlite, base64enc, htmlwidgets, forecast, dplyr, ggplot2, highcharter and [xplyr](https://github.com/jbkunst/xplyr). Put a Python interpreter with IPython, pandas, matplotlib, mlfeatures, polars and palmerpenguins on your PATH. The Python chunks use knitr’s external Python engine and emit the helper’s markup with `results: asis`.

The examples demonstrate an xplyr console report, framed and plain panels, adjustable column widths, an interactive Highcharter widget, and numbered pandas source. To publish the standalone slide deck, run `quarto render example.qmd --output index.html --embed-resources`.

## Use in your slides

Install the extension from your project directory with `quarto add jbkunst/quarto-flipbook`, or copy `_extensions/flipbook` into the project. Add `revealjs-plugins: [flipbook]` to the document YAML and load the helper once as shown in the example deck. With R:

```r
flipbook("R/airline-passengers.R")
flipbook("R/layers.R", output_title = "Plot")
flipbook("R/species.R", codewindow = FALSE)
flipbook("R/scatter.R", code_title = "Scatter", ratio = c(40, 60))
```

Python uses the same options (`codewindow=False`, `ratio=(40, 60)`). The default tab titles are the filename and **Console**. Both panels fill the remaining slide height by default. Set `--flipbook-height` in CSS to reserve a specific height.

An arrow reveals the next top-level expression, native R pipe stage, ggplot layer, or method in a chained Python expression. Multiline arguments appear together. An assigned R pipeline reveals its stages and binds the completed result. Python assignments are atomic. To combine adjacent stages, pass a partition of all one-based indices in order: `steps = list(1:2, 3, 4)` in R, or `steps=[[1, 2], [3], [4]]` in Python. Silent statements retain the last output. In the Highcharter example, advance from the observed stopping distances to the fitted curve and its confidence band. Hover a point or toggle a layer in the legend.

The helpers execute trusted scripts during rendering. Python supports stdout, values, HTML table representations and Matplotlib figures. The R helper passes htmlwidget dependencies to knitr and keeps each displayed widget mounted when you navigate.

The [Shiny course](https://jkunst.com/shiny-visualizacion-de-datos-con-R/2026/slides-01.html#/miremos-el-c%C3%B3digo) uses numbered R code, a 50/50 split and 7 × 3.8 inch figures.

## Example sources

The ggplot2 example adapts Gina Reynolds’s sequence of mappings, points, facets and colour from [The ggplot flipbook](https://evamaerey.github.io/ggplot_flipbook/ggplot_flipbook_xaringan.html) to the mpg data. The dplyr example uses the Star Wars data and the verb patterns in [Introduction to dplyr](https://dplyr.tidyverse.org/articles/dplyr.html). The Python order data are illustrative. The [penguin recipe flipbook](https://jkunst.com/quarto-flipbook/#/mlfeatures) adapts [Posit’s mlfeatures example](https://opensource.posit.co/blog/2026-12-03_mlfeatures-recipes/) to follow four birds through mean imputation, unknown levels, dummy encoding, normalization and PCA.

## Parameters

| Parameter | Default | Purpose |
|---|---|---|
| `path` | Required in Python, `NULL` in R | Local script. In R, supply either a path or a chunk name. |
| `code_mode` | `"cumulative"` | Reveal the code progressively, or use `"full"` to highlight each step in the complete script. |
| `steps` | Automatic | Groups of consecutive one-based stage indices covering the entire script. |
| `table_max_rows`, `table_max_cols` | 6 each | Positive integers limiting the HTML preview of a data frame. Dimensions refer to the complete result. |
| `output_wrap` | False | Preserve console line breaks by default. Use `TRUE` (R) or `True` (Python) to wrap long text within the output panel. |
| `ratio` | 50/50 | Two positive relative widths, code panel first. |
| `code_title`, `output_title` | Filename or chunk name, `"Console"` | Panel labels. |
| `codewindow` | True | Apply the window frame to both panels. |
| `number_lines` | False | Show line numbers and Quarto syntax highlighting. |
| `code_size` | Inherited | Code font size in slide pixels. |
| `fig_size` | R: 8 × 5⅓ in, Python: Matplotlib settings | Figure width and height in inches. |
| `chunk` | `NULL` (R only) | Name of an R chunk in a document rendered with knitr. |

For numbered R source with native Quarto syntax highlighting and wide figures, use `flipbook("R/airline-passengers.R", number_lines = TRUE, fig_size = c(7, 3.8))`. In Python use `flipbook("python/trend.py", number_lines=True, fig_size=(7, 3.8))`.

Use `flipbook("R/airline-passengers.R", code_size = 16)` to fit longer lines on one slide.

### Reuse a named chunk with knitr

In a Reveal.js document with `engine: knitr` and `revealjs-plugins: [flipbook]`, define the R code once and pass its label to the R helper. The two flipbook steps assign the values and display their sum (60).

````markdown
```{r sales, eval=FALSE, include=FALSE}
sales <- c(12, 18, 30)
sum(sales)
```

```{r}
source("_extensions/flipbook/flipbook.R")
flipbook(chunk = "sales")
```
````

**Python under knitr.** The Python helper accepts a script path. A document author can also retrieve a named Python block from knitr and pass its source to that same helper through a temporary file. This optional example uses reticulate to call Python from R.

````markdown
```{python sales_py, eval=FALSE, include=FALSE}
sales = [12, 18, 30]
sum(sales)
```

```{r, results='asis', echo=FALSE}
script <- tempfile(fileext = ".py")
writeLines(knitr::knit_code$get("sales_py"), script)
fb <- reticulate::import_from_path("flipbook", path = "_extensions/flipbook")
cat(fb$flipbook(script, code_title = "sales_py")$data)
```
````

The example deck uses a 1440 × 810 (16:9) canvas. Use `code_size = 16` in R or `code_size=16` in Python for 16 CSS pixels before Reveal scales the slide to the screen. Break long calls across source lines to keep their indentation readable.
