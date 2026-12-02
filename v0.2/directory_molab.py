# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "marimo>=0.23",
#     "plotly>=6",
#     "polars>=1.0",
#     "pyarrow; sys_platform == 'emscripten'",
# ]
# ///
"""Directory of GenAI disclosures (DAID), release v0.2: the notebook to share.

Runs on molab (https://molab.marimo.io) or in any marimo, without the daid package. It reads the
public, license-redacted files written by ``daid export`` (release/<run>/data and provenance):
``disclosures.parquet``, ``denominators.csv``, ``denominators_publishers.csv``, ``tools.csv``.
They are taken from the folder named by the environment variable DAID_DATA, else from the
notebook's folder (not in the browser), else from the public copy at BASE_URL: on a server polars fetches the URL with
its own reader; in the browser (WebAssembly, molab's ``/wasm`` link) Pyodide's ``pyfetch`` gets the
bytes, since sockets are not available there, and polars reads parquet through pyarrow (its own
parquet reader is not in the browser build).

Statement text is shown only where the article's license permits sharing an excerpt. The release
already leaves it out elsewhere; this notebook checks ``text_shareable`` again.

The wording follows manuscript/STYLE.md: the readers know research and publishing, not code.
"""

import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium", app_title="Directory of GenAI disclosures")


@app.cell(hide_code=True)
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _():
    import html
    import io
    import os
    import sys
    from pathlib import Path

    import plotly.graph_objects as go
    import polars as pl

    return Path, go, html, io, os, pl, sys


@app.cell(hide_code=True)
async def _(Path, io, mo, os, pl, sys):
    BASE_URL = "https://raw.githubusercontent.com/thomas-stoeger/daid-directory/main/v0.2/"
    SNAPSHOT = "12 June 2026"

    def _folders():
        yield os.environ.get("DAID_DATA")
        if sys.platform == "emscripten":  # copies that a site mounts can be incomplete
            return  # (marimo.app delivered a broken parquet file); download them instead
        try:
            yield mo.notebook_dir()
        except Exception:  # noqa: BLE001 - no notebook folder in some browser runtimes
            yield None

    def _local(name):
        for folder in _folders():
            if folder and (Path(folder) / name).exists():
                return Path(folder) / name
        return None

    async def _table(name, scan, read):
        """A local file; else the URL, fetched by polars on a server and by pyfetch in the browser."""
        if (local := _local(name)) is not None:  # bytes, since some browser file systems cannot be mapped
            return read(io.BytesIO(local.read_bytes()))
        if sys.platform != "emscripten":
            return scan(BASE_URL + name).collect()
        from pyodide.http import pyfetch  # in the browser: no sockets

        response = await pyfetch(BASE_URL + name)
        if not response.ok:
            raise OSError(f"HTTP {response.status} for {name}")
        return read(io.BytesIO(await response.bytes()))

    async def _parquet_reader():
        if sys.platform != "emscripten":
            return pl.read_parquet
        import micropip  # the browser's polars reads parquet only through pyarrow

        await micropip.install("pyarrow")
        return lambda source: pl.read_parquet(source, use_pyarrow=True)

    try:
        disc = await _table("disclosures.parquet", pl.scan_parquet, await _parquet_reader())
        den = await _table("denominators.csv", pl.scan_csv, pl.read_csv)
        den_pub = await _table("denominators_publishers.csv", pl.scan_csv, pl.read_csv)
        _tools = await _table("tools.csv", pl.scan_csv, pl.read_csv)
    except Exception as _error:  # noqa: BLE001 - shown to the reader instead of a traceback
        mo.stop(True, mo.callout(mo.md(
            f"The data could not be loaded ({type(_error).__name__}: {_error}). "
            f"They are expected at {BASE_URL}."), kind="danger"))

    TOOL_NAMES = dict(zip(_tools["id"].to_list(), _tools["name"].to_list()))
    VOCABULARY_VERSION = str(_tools["vocabulary_version"][0])
    disc = disc.with_columns(
        pl.when(pl.col("text_shareable")).then(pl.col(_c)).otherwise(pl.lit(None, pl.String))
        .alias(_c) for _c in ("primary_statement", "disclosure_text")
    )
    return BASE_URL, SNAPSHOT, TOOL_NAMES, VOCABULARY_VERSION, den, den_pub, disc


@app.cell(hide_code=True)
def _(go):
    STATES = {
        "used": "discloses a use",
        "not_used": "declares no use",
        "mixed": "mixed (a use and a statement of no use)",
        "unclear": "unclear",
    }
    COLORS = {"used": "#257de0", "not_used": "#f47230", "mixed": "#00b894", "unclear": "#f2a600"}
    LIGHT, INK, MUTE, GRID = "#cfe1f8", "#191919", "#666666", "#ececea"
    WHERE = {
        "dedicated": "section on AI",
        "declarations": "acknowledgements and other declarations",
        "body": "main text",
        "front": "front matter",
        "float": "figure or table caption",
        "supplementary": "supplement",
        "editorial": "editorial note",
        "other": "other",
    }
    PURPOSES = {
        "language_editing": "language editing", "writing_drafting": "writing or drafting",
        "paraphrasing": "paraphrasing", "translation": "translation",
        "summarization": "summarising", "title_keywords": "titles or keywords",
        "formatting": "formatting", "literature_search": "literature search",
        "reference_management": "references", "image_generation": "figures and images",
        "coding": "code", "data_analysis": "data analysis", "data_extraction": "data extraction",
        "transcription": "transcription", "idea_generation": "ideas",
        "review_feedback": "feedback on drafts", "survey_design": "survey design",
    }

    def style(fig, height, xtitle=None, ytitle=None, legend=True):
        fig.update_layout(
            height=height, template="simple_white", showlegend=legend,
            font=dict(family="system-ui, -apple-system, sans-serif", size=12, color=INK),
            margin=dict(l=8, r=16, t=36 if legend else 8, b=40),
            legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title=""),
            bargap=0.3, hoverlabel=dict(bgcolor="white", font_color=INK),
        )
        fig.update_xaxes(title=xtitle, gridcolor=GRID, linecolor="#9c9c9c", tickfont_color=MUTE)
        fig.update_yaxes(title=ytitle, gridcolor=GRID, linecolor="#9c9c9c", tickfont_color=MUTE,
                         automargin=True)
        return fig

    def hbars(labels, values, title, height=None, color="#257de0"):
        """Horizontal bars, largest on top; a count beside each bar."""
        fig = go.Figure(go.Bar(
            x=values[::-1], y=labels[::-1], orientation="h", marker_color=color,
            text=[f"{v:,}" for v in values[::-1]], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %{x:,}<extra></extra>"))
        style(fig, height or 60 + 24 * len(labels), xtitle=title, legend=False)
        return fig

    return COLORS, LIGHT, MUTE, PURPOSES, STATES, WHERE, hbars, style


@app.cell(hide_code=True)
def _(SNAPSHOT, den, disc, mo, pl):
    _n = disc.height
    _count = dict(disc.group_by("polarity").len().iter_rows())
    _articles = int(den["articles"].sum())
    _shown = int(disc["text_shareable"].sum())

    def _stat(value, label, caption=None):
        return mo.stat(f"{value:,}", label=label, caption=caption, bordered=True)

    mo.vstack([
        mo.md(f"""
# Directory of GenAI disclosures

Journals ask authors to state whether they used generative AI (GenAI). This notebook lists
the articles in PubMed Central whose full text contains such a statement: that GenAI was used,
or that it was not. We searched {_articles:,} open-access articles and author manuscripts, as
obtained on {SNAPSHOT}. Each article with a statement is an *entry* of the directory.

A computer program found and classified the statements with fixed rules. Its results have not
yet been compared with labels made by people, so no accuracy is given. A statement that no GenAI
was used is not evidence that none was used, and an article without a statement may come from a
journal that does not ask for one.
"""),
        mo.hstack([
            _stat(_n, "entries"),
            _stat(_count.get("used", 0), "disclose a use"),
            _stat(_count.get("not_used", 0), "declare no use"),
            _stat(_count.get("mixed", 0), "mixed", "a use and a statement of no use"),
        ], widths="equal", gap=0.5),
        mo.md(
            f"The text of the statements is shown for {_shown:,} entries, whose license permits "
            "sharing an excerpt. For the others, follow the link to the article."
        ).style({"color": "#666666", "font-size": "0.9rem"}),
    ])
    return


@app.cell(hide_code=True)
def _(den_pub, mo, pl):
    _recent = (den_pub.filter(pl.col("year").is_between(2025, 2026))
               .group_by("publisher_group").agg(pl.col("articles").sum())
               .filter(pl.col("articles") >= 10_000).sort("articles", descending=True))
    BIG_PUBLISHERS = _recent["publisher_group"].to_list()
    trend_publisher = mo.ui.dropdown(
        options=["all publishers", *BIG_PUBLISHERS], value="all publishers", label="Publisher")
    return BIG_PUBLISHERS, trend_publisher


@app.cell(hide_code=True)
def _(COLORS, den, den_pub, go, mo, pl, style, trend_publisher):
    if trend_publisher.value == "all publishers":
        _d = den.group_by("year").agg(pl.col("articles", "disclosures", "use", "no_use").sum())
    else:
        _d = den_pub.filter(pl.col("publisher_group") == trend_publisher.value)
    _d = _d.filter(pl.col("year").is_between(2019, 2026)).sort("year")
    _fig = go.Figure()
    for _col, _name, _color in (
        ("disclosures", "any disclosure", "#191919"),
        ("no_use", "declares no use", COLORS["not_used"]),
        ("use", "discloses a use", COLORS["used"]),
    ):
        _share = (100 * _d[_col] / _d["articles"]).to_list()
        _fig.add_scatter(
            x=_d["year"].to_list(), y=_share, name=_name, mode="lines+markers",
            line=dict(color=_color, width=2), marker=dict(size=8),
            customdata=list(zip(_d[_col].to_list(), _d["articles"].to_list())),
            hovertemplate=_name + ", %{x}: %{y:.2f}% (%{customdata[0]:,} of %{customdata[1]:,})"
                          "<extra></extra>")
    style(_fig, 340, ytitle="share of the year's articles (%)")
    _fig.update_xaxes(dtick=1)
    _fig.update_yaxes(rangemode="tozero")
    mo.vstack([
        mo.md("## How often articles contain a disclosure"),
        trend_publisher,
        _fig,
        mo.md(
            "Share of all articles of each year. 2026 covers January to early June only. "
            "A publisher is counted with its imprints and the publishers it owns (below). "
            "Mixed entries count as a use."
        ).style({"color": "#666666", "font-size": "0.9rem"}),
    ])
    return


@app.cell(hide_code=True)
def _(BIG_PUBLISHERS, COLORS, LIGHT, den_pub, go, mo, pl, style):
    _p = (den_pub.filter(pl.col("year").is_between(2025, 2026)
                         & pl.col("publisher_group").is_in(BIG_PUBLISHERS))
          .group_by("publisher_group").agg(pl.col("articles", "disclosures", "use").sum())
          .with_columns(any=100 * pl.col("disclosures") / pl.col("articles"),
                        use_share=100 * pl.col("use") / pl.col("articles"))
          .sort("any"))
    _fig = go.Figure()
    _fig.add_bar(
        y=_p["publisher_group"].to_list(), x=_p["any"].to_list(), orientation="h",
        name="any disclosure", marker_color=LIGHT, width=0.7,
        text=[f"{v:.1f}" for v in _p["any"]], textposition="outside", cliponaxis=False,
        customdata=list(zip(_p["disclosures"].to_list(), _p["articles"].to_list())),
        hovertemplate="%{y}: %{x:.1f}% (%{customdata[0]:,} of %{customdata[1]:,})<extra></extra>")
    _fig.add_bar(
        y=_p["publisher_group"].to_list(), x=_p["use_share"].to_list(), orientation="h",
        name="discloses a use", marker_color=COLORS["used"], width=0.35,
        customdata=_p["use"].to_list(),
        hovertemplate="%{y}, use: %{x:.1f}% (%{customdata:,})<extra></extra>")
    style(_fig, 80 + 26 * _p.height, xtitle="share of 2025–26 articles (%)")
    _fig.update_layout(barmode="overlay")
    mo.vstack([
        mo.md("## Publishers, articles of 2025 and 2026"),
        _fig,
        mo.md(
            "Publishers with at least 10,000 articles in these years. A publisher is counted "
            "with its imprints and the publishers it owns; Taylor & Francis, for example, "
            "includes Dove, Routledge, F1000 and PeerJ. The preprint servers bioRxiv and medRxiv "
            "are one group. How often a publisher's articles contain a disclosure depends on what "
            "its authors are asked, so two publishers should not be compared without knowing that."
        ).style({"color": "#666666", "font-size": "0.9rem"}),
    ])
    return


@app.cell(hide_code=True)
def _(PURPOSES, STATES, TOOL_NAMES, WHERE, disc, mo, pl):
    def _options(column, minimum=1, names=None):
        _counts = (disc.select(pl.col(column).explode() if disc.schema[column] == pl.List(pl.String)
                               else pl.col(column))
                   .drop_nulls().to_series().value_counts(sort=True))
        _counts = _counts.filter(pl.col("count") >= minimum)
        return {(names or {}).get(v, v): v for v in _counts[_counts.columns[0]].to_list()}

    f_state = mo.ui.multiselect(
        options={v: k for k, v in STATES.items()}, value=list(STATES.values()),
        label="What the article states")
    f_years = mo.ui.range_slider(start=2010, stop=2026, value=[2023, 2026], step=1,
                                 show_value=True, label="Years")
    f_publisher = mo.ui.dropdown(options=_options("publisher_group", 20), searchable=True,
                                 label="Publisher")
    f_field = mo.ui.dropdown(options=_options("field"), searchable=True, label="Field")
    f_country = mo.ui.dropdown(options=_options("first_author_country", 20), searchable=True,
                               label="First author's country")
    f_tool = mo.ui.multiselect(options=_options("tools_used", 5, TOOL_NAMES),
                               label="Tool named in a use")
    f_purpose = mo.ui.multiselect(options=_options("tasks", 1, PURPOSES), label="Purpose of a use")
    f_where = mo.ui.multiselect(options={v: k for k, v in WHERE.items()
                                         if k in set(disc["primary_location"].drop_nulls())},
                                label="Where the statement is")
    f_text = mo.ui.text(placeholder="e.g. proofreading", label="Statement contains")
    return (f_country, f_field, f_publisher, f_purpose, f_state, f_text, f_tool, f_where,
            f_years)


@app.cell(hide_code=True)
def _(f_country, f_field, f_publisher, f_purpose, f_state, f_text, f_tool, f_where, f_years,
      mo):
    mo.vstack([
        mo.md("## Browse the entries"),
        mo.hstack([f_state, f_years], justify="start", gap=1.5, wrap=True),
        mo.hstack([f_publisher, f_field, f_country], justify="start", gap=1.5, wrap=True),
        mo.hstack([f_tool, f_purpose, f_where], justify="start", gap=1.5, wrap=True),
        f_text,
    ])
    return


@app.cell(hide_code=True)
def _(disc, f_country, f_field, f_publisher, f_purpose, f_state, f_text, f_tool, f_where,
      f_years, pl):
    def _any_of(column, values):
        return pl.col(column).list.eval(pl.element().is_in(values)).list.any()

    _keep = [pl.col("polarity").is_in(list(f_state.value)),
             pl.col("year").is_between(*f_years.value)]
    if f_publisher.value:
        _keep.append(pl.col("publisher_group") == f_publisher.value)
    if f_field.value:
        _keep.append(pl.col("field") == f_field.value)
    if f_country.value:
        _keep.append(pl.col("first_author_country") == f_country.value)
    if f_tool.value:
        _keep.append(_any_of("tools_used", list(f_tool.value)))
    if f_purpose.value:
        _keep.append(_any_of("tasks", list(f_purpose.value)))
    if f_where.value:
        _keep.append(pl.col("primary_location").is_in(list(f_where.value)))
    if f_text.value.strip():
        _keep.append(pl.col("disclosure_text").str.to_lowercase()
                     .str.contains(f_text.value.strip().lower(), literal=True))
    selected = disc.filter(pl.all_horizontal(_keep))
    return (selected,)


@app.cell(hide_code=True)
def _(COLORS, MUTE, PURPOSES, STATES, TOOL_NAMES, WHERE, go, hbars, mo, pl, selected, style):
    def _top(column, names, n=12, uses_only=True):
        _d = selected.filter(pl.col("polarity").is_in(["used", "mixed"])) if uses_only else selected
        _c = (_d.select(pl.col(column).explode()).drop_nulls().to_series()
              .value_counts(sort=True).head(n))
        return [names.get(v, v) for v in _c[column].to_list()], _c["count"].to_list()

    if selected.height == 0:
        _out = mo.md("No entry matches these choices.")
    else:
        _by_year = selected.group_by("year", "polarity").len().sort("year")
        _fig = go.Figure()
        for _state in ("not_used", "used", "mixed", "unclear"):
            _s = _by_year.filter(pl.col("polarity") == _state)
            if _s.height:
                _fig.add_bar(x=_s["year"].to_list(), y=_s["len"].to_list(),
                             name=STATES[_state].split(" (")[0], marker_color=COLORS[_state],
                             marker_line=dict(color="white", width=1),
                             hovertemplate="%{x}: %{y:,}<extra>" + STATES[_state] + "</extra>")
        style(_fig, 300, ytitle="entries")
        _fig.update_layout(barmode="stack")
        _fig.update_xaxes(dtick=1)
        _tools = _top("tools_used", TOOL_NAMES)
        _purposes = _top("tasks", PURPOSES)
        _where = _top("primary_location", WHERE, uses_only=False)
        _uses = selected.filter(pl.col("polarity").is_in(["used", "mixed"])).height
        _out = mo.vstack([
            mo.md(f"**{selected.height:,}** entries match, **{_uses:,}** of them disclose a use."),
            _fig,
            mo.hstack([
                hbars(*_tools, "entries that disclose a use") if _tools[0] else mo.md(""),
                hbars(*_purposes, "entries that disclose a use") if _purposes[0] else mo.md(""),
            ], widths="equal", gap=1),
            mo.md("Left: tools named in statements of use. Right: what GenAI was used for, as "
                  "far as the statement says. An entry can name several.")
            .style({"color": MUTE, "font-size": "0.9rem"}),
            hbars(*_where, "entries", color="#666666"),
            mo.md("Where the statement is, for all matching entries.")
            .style({"color": MUTE, "font-size": "0.9rem"}),
        ])
    _out
    return


@app.cell(hide_code=True)
def _(PURPOSES, STATES, TOOL_NAMES, WHERE, mo, pl, selected):
    def _names(column, names):
        return pl.col(column).list.eval(pl.element().replace(names)).list.join(", ")

    rows = (selected.sort("year", "pmcid", descending=True, nulls_last=True).select(
        pl.col("pmcid").alias("PMCID"),
        pl.col("year").alias("year"),
        pl.col("journal_name").alias("journal"),
        pl.col("publisher_group").alias("publisher"),
        pl.col("polarity").replace(STATES).alias("states"),
        _names("tools_used", TOOL_NAMES).alias("tools"),
        _names("tasks", PURPOSES).alias("purposes"),
        pl.col("primary_location").replace(WHERE).alias("where"),
        pl.col("primary_statement").fill_null("(text not shareable; see the article)")
        .alias("statement"),
    ))
    table = mo.ui.table(rows, selection="single", page_size=12, show_column_summaries=False,
                        wrapped_columns=["statement"], freeze_columns_left=["PMCID"],
                        label="Select a row to read all its statements.")
    table
    return (table,)


@app.cell(hide_code=True)
def _(disc, html, mo, pl, table):
    _chosen = table.value
    if _chosen is None or len(_chosen) == 0:
        _out = mo.md("")
    else:
        _id = _chosen["PMCID"][0]
        _a = disc.filter(pl.col("pmcid") == _id).row(0, named=True)
        _url = f"https://pmc.ncbi.nlm.nih.gov/articles/{_id}/"
        _text = _a["disclosure_text"]
        _body = (html.escape(_text) if _text else
                 "The license of this article does not permit sharing its text here.")
        _doi = f' · <a href="https://doi.org/{html.escape(_a["doi"])}" target="_blank">DOI</a>' \
            if _a["doi"] else ""
        _out = mo.Html(
            f'<div style="border-left:3px solid #257de0;padding:.4rem .9rem;margin:.6rem 0">'
            f'<div style="font-size:.9rem;color:#666">{html.escape(_a["journal_name"] or "")}, '
            f'{_a["year"] or ""} · <a href="{_url}" target="_blank">{_id} at PubMed Central</a>'
            f'{_doi} · license: {html.escape(_a["license"] or "unknown")}</div>'
            f'<p style="margin:.5rem 0 .2rem">{_body}</p></div>')
    _out
    return


@app.cell(hide_code=True)
def _(BASE_URL, VOCABULARY_VERSION, mo):
    mo.md(f"""
## About the data

Release v0.2 of the directory, list of search terms and tool names of {VOCABULARY_VERSION}.
The files this notebook reads are at [{BASE_URL}]({BASE_URL}); `data_dictionary.md` in the
release describes every column. The text of a statement belongs to the authors of the article
and is shared only where the article's license permits it. Counts of articles include the few
works that are present twice, as the author's manuscript and as the publisher's version.
""").style({"font-size": "0.92rem"})
    return


if __name__ == "__main__":
    app.run()
