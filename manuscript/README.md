# Manuscript

[Read the PDF](../output/pdf/Skyharmonic.pdf) or [use the text edition](Skyharmonic.md).

Appendices O and P show how keeping place and time together changes the displayed combinations and why a false match can still look precise. Both heatmaps are computed from the generated opening example. See the [24-case comparison](../docs/pair-check.md). When changing these inputs, run `python3 -m sky.study.report` before typesetting to refresh the chart data.

The editable source is [paper.py](paper.py), with [layout.py](layout.py) providing typesetting. Both the PDF and Markdown are generated. Change the source when updating the paper. All graphs use public aggregate outcomes or the simulated illustration in the release. Real tracks and recordings are never embedded.

From the repository root with the pinned requirements installed, run the following.

```sh
python3 tools/verify.py
python3 manuscript/paper.py --proof
python3 manuscript/paper.py
```

The proof goes to `tmp/pdfs`. The production build stops on a page overflow or undersized table entry. It uses a fixed document date for reproducibility. After adding or changing the PDF, run `python3 -m sky.study.report` followed by `python3 -m sky.portable` to update the viewer. The stable report uses the complete set of verified release files. Treat the archive-input preparation and any prospective field collection as separate work.

Appendices I–K cover the 2.0 recording selector and interactive solver separately from the original study. Check the anonymous rows and actual control counts with `python3 -S tools/verify.py --require-day` before typesetting. The direct waveform and window timing protocols in `docs` identify the source editions, scope and limitations.

Appendices L–N report the masked pitch test, multi-tone ablations and recovery of artificial clock errors. Run `python3 -S tools/check_prediction.py` to recompute the anonymous decisions. The [design](../docs/clock-design.md) and [control report](../docs/prediction-check.md) distinguish the two reversal conditions.
