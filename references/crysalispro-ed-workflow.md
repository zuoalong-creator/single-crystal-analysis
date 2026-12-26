# CrysAlisPro / CrysAlisPro-ED workflow

Use for data reduction, MicroED/3DED processing, Proffit Merge, Finalizer, SCALE3 ABSPACK, GRAL and investigation of missing or inconsistent reflections. Check labels and commands against the help for the active release. The audit and comparison procedures below are analysis recommendations. Record which steps actually ran.

## Decide which operation is supported

| Available evidence | Appropriate operation | What it establishes |
|---|---|---|
| Frames, scan geometry and a verified per-crystal orientation | Native PROFFIT integration | A new integration if new profiles and logs confirm the run |
| Compatible pre-finalization `.rrpprof` files | Proffit Merge, then refinalize the merged profiles | A native multi-crystal reduction |
| A single `.rrpprof` | Refinalize within integrated coverage | Alternative scaling, filtering, symmetry or export |
| Exported HKL or MTZ intensities | External reindexing, scaling and optional averaging | A secondary intensity combination subject to previous processing |
| Frames processed by an external pixel integration method | Report that method, geometry, masks, background, uncertainty model and provenance | External integrated intensities only for the positions actually processed |
| Frames, peak tables, a reconstructed run or a loaded HKL display | Inspect spots, geometry or indexing | Display or diagnostic evidence only |

Native processing usually follows frames → peak search and indexing → PROFFIT integration → `.rrpprof` → Finalizer, scaling and GRAL → `.hkl` and `.p4p`. Opening an external result in a native viewer leaves its provenance unchanged. A pixel spot check alone supplies neither a complete integration nor calibrated uncertainties. The command `dc microeddc` concerns stage control and has no role in offline reduction.

## Protect the experiment and verify the installation

1. Read the producer version near `CRYSALIS DATA REDUCTION` in the relevant `*_red.sum`. Compare the active installation, frame format and experiment metadata. Treat newer projects in an older release as read-only until compatibility is established. Successfully displaying frames provides limited evidence about writing project files.
2. Use the Windows offline entry point for processing. Decline data-collection configuration unless explicitly requested for an authorized instrument. For an unfamiliar release, try a bundled test such as `help\ideal_small.zip` and `dc.par` where available. This checks operation only. Verify project compatibility separately.
3. Keep originals immutable. Work in a fresh, fully extracted copy with its scan definitions, frames, instrument files, profiles, reflection exports and logs. Before relocation, close the working project and inspect active paths in `.run`, `.par`, macros, linked directories and output settings. A folder copy may still point to the source.
4. Back up the working definitions. Preview path changes and redirect only the active references that need relocation. Retain historical paths in logs as provenance. Verify resolved read locations, frame counts and hashes, working directory and a fresh output name before any write. If a write target could resolve to the source, confine work to inspection until corrected. Check new outputs and source integrity afterwards.

## Inventory and identify distinct acquisitions

- Treat `.par`, `.xpar` and `.run` as experiment or scan definitions. Preserve `.pht` or equivalent peak tables, `.rrpprof` integrated profiles, `.p4p` cell and orientation files, `.hkl` reflections including extended fields, `*_red.sum` reduction history and any `.mac` scripts. Preserve `.grl` and setting-change backups such as `.hklgral` and `.p4pgral` when present.
- Make a per-crystal scan manifest with run identifiers, ordered frame numbers, angles, scan direction, exposure, acquisition times where available and file hashes such as SHA-256. Compare overlapping subsequences, copied frames, alternate exports and repeated reductions. Check pixel content and acquisition metadata if headers have changed. Distinct hashes alone cannot establish independent measurements.
- Count each physical exposure once in a combination. Keep alternative processing of the same exposures as separate branches. Distinguish genuinely repeated scans from duplicate files and track dose or motion across scans of one crystal. Group related scans together for independent-crystal tests.
- Reconcile the probe, instrument, accelerating voltage where applicable, wavelength, detector geometry and calibration against acquisition records. Flag inconsistent export metadata before reprocessing or assigning scattering factors.

## Import and calibrate

Open native experiments through their project or `.par` / `.xpar` files. For external frames or a reconstruction use Import/Export. Prefer a supported detector header. Esperanto conversion requires a documented geometry and orientation.

1. Verify first and last frames, filename separator, terminator and number width, scan axis and direction, exposure, wavelength, distance, beam center, pixel size and image orientation. Select SM or PX according to the intended workflow. Small molecules and frameworks usually follow SM.
2. Overlay masks, the beamstop, detector gaps and predicted positions on early, middle and late frames. Validate an imported instrument model against a known standard in the same configuration where possible.
3. Run Peak Hunting and Unit Cell Finding. Test `Reindexation with current cell` and `Refine instrument model` iteratively as appropriate. Refind the cell after material changes. Compare prediction residuals and coverage over detector position and scan angle, cell stability and the plausibility of refined parameters.
4. Fix independently calibrated quantities where needed to separate beam center, distance, cell and orientation errors. Transfer a `specific parameter file` only across compatible instrument, detector, optics, voltage and wavelength configurations. Keep its standard and date, then repeat peak search and indexing. An X-ray calibration is inappropriate for a MicroED instrument.

## Index and verify changes of basis

1. Inspect strong and weak frames throughout the scan. Set a peak threshold using genuine weak spots and adjacent background. Use `Integration at pixel position` where available. For anisotropic lattices, consult release help for independent direction tolerances such as `UM I crit1 crit2 crit3`.
2. Compare indexed and unindexed peak distributions, prediction residuals and cell stability across the scan. Use Ewald Explorer or Lattice-IT to isolate coherent periodicities and recheck against the full peak table. Require a distinct, reproducible second lattice before treating unexplained spots as another domain. Consider diffuse scattering, movement and model error.
3. Compare reduced cells and axis choices with Lattice Transformation. Keep the original orientation matrix (UB) for each crystal and scan segment. A common cell can have many orientations. A combined display of several runs does not justify a single UB for integration.
4. Specify the matrix direction and vector convention. For column indices `h_new = M h_old` with unchanged laboratory frame and `q = UB h`, use `UB_new = UB_old M⁻¹`. Check round trips, reciprocal vectors, d spacings, predicted detector positions and angles before any cell averaging or refit. Verify that exported indices, cell axes, symmetry operations and downstream instructions all refer to the same setting.
5. For subcells, supercells or centering changes, record the determinant, allowed integer subset, unmapped classes and what the original indexing could observe. Test parity and centering in both settings. Keep nonintegral or excluded classes separately without rounding. A subset matching strong peaks can support a candidate UB while leaving superstructure reflections untested. Return to less restricted indexing and frame integration to recover unmeasured classes.

## Integrate with PROFFIT and account for losses

For profile changes, alternative orientations and disputed exclusions, see sections B–D of the [refinement review](refinement-audit.md). Keep reduction rejections separate from refinement omissions.

Use `Data reduction with options` for changes to predictions, integration masks, frame selection during integration, profiles, background, profile rejection or an extension beyond the integrated resolution. Start in a separate branch to avoid stale intermediate files.

- Compare 3D and 2D profile fitting where supported. Test standard averaging against smart/local background while checking that unmodeled domains do not contaminate the background estimate.
- Document blocked, empty, displaced or damaged ranges in Run/Frame Selector and preserve `FramesSelectionStatus.ini` if present. Test frame-by-frame model following for slight drift or split ranges for abrupt movement. Retain the original selection as a control.
- Inspect prediction errors, profile quality, overlap, background failures, masks, saturation, exclusions and saved counts in the matching interval of `*_red.sum`. Distinguish planned frames, acquired frames, frames read, frames used in integration, and observations retained after scaling and export.
- Where an unmerged MTZ or equivalent record is available, identify batches with actual observations and map them to run and angle using their headers. Report occupied angular intervals, gaps, and counts by run. Batch identifiers may be renumbered or span several frames. The first and last header alone cannot establish continuous useful coverage. If no frame mapping survives, state that limitation.
- Compare successive observation lists in a common setting using source, batch, index and multiplicity where available. Account for symmetry averaging, scaling, rounding, filtering and format changes before assigning a loss. Trace unexplained discrepancies upstream. Missing records cannot automatically be called rejected outliers. A mask or skipped location concerns the affected measurement and gives no basis for removing every equivalent.
- When comparing reductions, report lost and gained unique indices, common-shell statistics and a fixed-model comparison over the same reflections where possible. Check that scales propagate to both I and σ(I). A higher nominal resolution or lower strong-data residual can accompany serious coverage loss. Change one suspected cause at a time when diagnosing it.

## Refinalize, scale and examine symmetry

Use Refinalize or `dc rrp` where supported to process an existing `.rrpprof`. Confirm which profile is selected. Refinalization can alter corrections, error estimates, output filters, symmetry and format within recorded coverage. Restoring missing profiles or extending the integrated limit requires returning to frames.

Inspect Results Inspector/Graphs for scale, Rint, lattice or model drift versus frame and resolution. Compare trends to the actual contributing intervals. In Finalizer, verify the relevant controls.

| Panel | Review |
|---|---|
| Sample | Experiment, cell, formula, lattice and Friedel treatment |
| Corrections | Frame scales, empirical terms, A/B factors, detector-area effects and applicability of numerical absorption |
| Space group | Automatic or interactive GRAL, optional solution |
| Filters and limits | Run/frame filters, rejection, completeness, resolution limits and statistics printout |
| Output | New name and directory, format, batch fields |

SCALE3 ABSPACK uses redundant equivalents to fit scale and correction terms. Begin with a simple stable model for weak or sparse data. Compare added terms against skipped scales, clusters, correction curves, outliers and all-data statistics. Document Friedel treatment during scaling separately from final merging. Avoid selecting a correction by its fit to a small training subset alone.

In interactive GRAL, inspect centering exceptions, Niggli transformation, setting, Bravais alternatives, normalized intensity statistics, absence classes, candidate-group Rint and HKL viewer overlays. Record measured counts, significant violations at a stated threshold and their intensities. Check which classes were already suppressed by indexing or export. An unobserved class cannot verify an extinction rule. Retain plausible subgroups when crystals disagree or strong violations persist. Verify formula and Z independently.

### Check apparent forbidden reflections on frames

- Choose the disputed indices, nearby allowed positive controls and local background controls before measuring. Predict positions and rocking intervals independently for each crystal from its validated geometry. Use a fixed extraction rule for detector and angular windows based on local profiles and prediction uncertainty. Avoid recentering on the brightest nearby pixel.
- Save original frame crops with predictions, adjacent frames and competing spots from nearby reflections or other domains. Inspect rocking profiles, centroid offsets, background, overlap, detector edges, saturated tails, masks and the direct beam. Confirm that allowed control spots are recovered. Mark blocked, unresolved or poorly predicted positions as inconclusive.
- Compare equivalent observations and crystals individually. Keep reproducible violations visible in a less restricted branch. Separate observed intensity from interpretations such as multiple scattering, overlap or genuine symmetry lowering. A window sum cannot by itself determine the space group.

## Merge compatible datasets

For native merging use the Data Reduction tab (`Proffit merge`) or the 3DED Results Viewer where available. Some version 41 help packages list `xx proffitmergedlg` / `xx pmd`. The older `xx proffitmerge` has a two-input file-order prompt. Verify the syntax and input order in the installed help before use. See [Rigaku's Proffit Merge guide](https://rigaku.com/products/crystallography/learning/cap-tip010).

1. Establish compatible phase, cell metrics and volume, common indexing and axis arrangement, and the same defensible working space group. Resolve domain conflicts first. For different GRAL suggestions, prepare compatible lower-symmetry inputs where justified or keep them separate. Examine common-reflection agreement by shell, scales and intensity ranges.
2. Add the corresponding `.rrpprof` files. Review the displayed cell, crystal system, volume, completeness and minimum d spacing. Test a compatible core against wider combinations. Inspect the impact of extreme intensity ranges on scaling and effective signal.
3. Save a named `.mac` with `Create a script` or `Create and run script` in a new directory. Check paths before execution. Select the newly merged profiles in the reduction results and refinalize. Retain the macro, inputs, merged profiles, log and final exports.
4. Compare coverage, multiplicity, CC½, mean I/σ(I), R statistics, scale stability and rejection by shell. Where a model exists, compare maps and ADPs and test fixed coordinates, occupancies and displacement parameters against each input.

For external intensity combinations, retain observation provenance and any prior symmetry averaging, filters, correction and uncertainty history. Distinguish concatenated, scaled-unmerged and averaged files. Batch fields aid bookkeeping. For external pixel integration, also retain per-crystal UB, prediction list, frame mapping, profile or aperture, background, overlap and variance diagnostics. Document restrictions on sampled indices. Avoid counting the same exposure through both methods.

## Choose resolution limits for weak ED

Assess shell-wise CC½ with the count of repeated groups, mean I/σ(I), completeness, redundancy, R statistics, map stability and chemical connectivity. Multiple scattering can complicate Rint. Random half sets may share crystal-specific errors, so also compare disjoint crystal groups when possible. Report the tested cell, symmetry, Friedel convention, theoretical denominator and any signal selection. Count measured weak and negative intensities for geometric coverage.

Where supported, add CC½ to the dataset printout in Refinalize under Filters and limits. Test cutoffs within existing coverage there and retain the outcome of each trial. Use new integration for a higher-resolution extension beyond the profiles. See [Rigaku's guidance on weak ED statistics and resolution limits](https://rigaku.com/products/crystallography/learning/cap-tip020).

## Record the outcome

For each consequential branch save producer and installed versions, active working path, inputs, chosen menu or macro, output names, settings, exclusions and warnings. Compare the cell, symmetry, effective angular coverage, counts, resolution and shell statistics before and after. Confirm completion by checking the new files, their contents, timestamps or hashes and matching log entries. Describe uncertain operations as unverified. Keep paths and diagnostic artifacts in the private project record and remove identifying details from shared examples.
