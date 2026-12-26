# Olex2 1.5 workflow for weak MicroED and COF structures

Use this reference for solution, model building, refinement, maps, disorder, twinning, metadata, and experimental CrystalX use in Olex2 1.5 or a nearby release. Menu labels can change inside the 1.5 line; prefer the active installation's help and preserve a History branch before changing method, symmetry, or reflection data.

## Contents

1. Probe and software preflight
2. CrysAlisPro-to-Olex2 handoff
3. Electron scattering and ED refinement modes
4. Space-group and solution ladder
5. Model-building and refinement ladder
6. Disorder, restraints, and parameter control
7. Twinning and multi-crystal distinctions
8. Maps, reflection diagnostics, and omission policy
9. Porous frameworks, solvent, and interpenetration
10. CrystalX experimental branch
11. Reporting and acceptance gates
12. Portable project and replay

## 1. Probe and software preflight

Establish the probe from acquisition records before choosing scattering factors. Sections on ED are conditional on verified electron data. For SCXRD, use the corresponding wavelength, X-ray factors, anomalous terms and correction model. For unknown or conflicting provenance, resolve the conflict before quantitative refinement. Check the actual build, executable paths, available modules and licenses. Consult the [OlexSys ED documentation](https://www.olexsys.org/olex2/docs/tasks/refining-ed-structures/) and installed help for that version.

Before opening a structure:

1. Copy `.ins/.res`, `.hkl`, any linked `.fab`, `.cif`, `.cif_od`, `.p4p`, `.fcf`, `.lst`, and reduction logs to a derived Olex2 folder. Keep raw/reduction outputs unchanged.
2. Ensure the structural instruction file and chosen `.hkl` describe the same cell, setting, space group, wavelength/probe, and indexing basis. Olex2 can remember an HKL path in a REM line, so inspect the actual active file.
3. Record formula, Z, expected asymmetric-unit non-H site count, CrysAlisPro producer version, Olex2 version, and solver/refiner versions.
4. Keep each materially different space group, data cutoff, merge, twin, or model-assisted hypothesis as a named folder or Olex2 History branch. If History is used, enable HKL reversion when the reflection source differs.
5. Define the target: publication model, de novo candidate, or skeleton only. A skeleton target permits higher residuals and unresolved guest/disorder, not fabricated connectivity.

## 2. CrysAlisPro-to-Olex2 handoff

The normal handoff is:

`raw frames -> PROFFIT -> .rrpprof -> Finalizer/ABSPACK/GRAL -> .hkl + .p4p + .cif_od -> Olex2 .ins/.res`

- Merge compatible MicroED crystals in CrysAlisPro with Proffit Merge at the `.rrpprof` stage, then refinalize. Do not call concatenated finalized HKLs a native merge.
- Preserve individual finalized data sets in addition to the merged data. For a merged-data skeleton, check the fixed model against each source crystal when available. Identify missing original data and limit claims accordingly.
- Put the correct `.cif_od` beside the structure files. Olex2 Report mines this file for data-collection metadata and displays conflicts among sources.
- For ordinary kinematical refinement, start from a matching `.ins` and `.hkl`; Olex2 can also open a complete CIF and extract embedded reflections.
- For the CrysAlisPro N-Beam route, verify the supported dynamic data product (for example `*_dyn.cif_cap` with frame, orientation and reflection information) and the applicable licensed interface. A normal `.hkl` or a merged HKLF4 does not become dynamical data by renaming it.

## 3. Electron scattering and ED refinement modes

### Kinematical refinement

- Select `olex2.refine` or SHELXL as appropriate, but confirm that electron rather than X-ray scattering factors are active.
- In builds offering ED SFAC under Work > Refine, inspect available tables (examples include Peng, UCLA and CAP). Check coefficient provenance, parameterization, element order and expanded SFAC after import and again after a solver or editor rewrites the file. Existing lines may be carried over unchanged. Inspect the refiner log as well. A matching wavelength by itself is insufficient.
- Dynamical scattering can increase kinematical ED residuals. Neither a high nor a low R value settles model validity. Use matched-data comparisons, geometry, displacement parameters, maps and independent support.
- C, N, and O have similar ED scattering and often cannot be assigned by peak height alone. Use stoichiometry, bonding, displacement behavior, chemistry, residual maps, and independent data sets.
- Test EXTI only after the non-H skeleton is stable. ED examples can refine very large EXTI values because the correction contains the small electron wavelength cubed. Compare a branch without EXTI and reject an unstable or merely compensating term.

### N-Beam dynamical refinement

- Build and name the atom model kinematically first; unstable labels, disorder, or connectivity should not be delegated to N-Beam.
- Confirm that the installed interface recognizes the dynamic data product. Verify treatment of solvent and external contributions in that build. Keep a kinematical reference with the same chemistry.
- Check convergence with beam count, integration points, angular grouping, thickness, scale updates and profile span. Report actual settings and how they were selected. Keep individual orientations and frame ranges. A merged intensity usually loses the required information.
- Use `Analyse Groups` and inspect the worst reflections and profile plots. Do not omit whole groups simply because they fit poorly; first test frame geometry, scale, thickness, beam selection, damage, and model error.
- Test absolute structure only with suitable data, explicit hand comparisons, calibrated geometry and a validated dynamical method. Ordinary real-factor kinematic intensities or choosing one enantiomorphic setting cannot assign the hand.
- Custom elastic Bloch-wave simulations are a separate prediction test. Check orientation conventions, beam convergence, first-order limit and flux conservation when absorption is absent. Estimate scale and effective thickness on work data only. State omissions such as absorption, thickness distribution or crystal bending. Never substitute prediction scores for refinement residuals or call such a test N-Beam or Jana/Dyngo refinement.

## 4. Space-group and solution ladder

### Before solution

- Use `Work > Solve > Suggest SG` as one opinion, not proof. Compare it with CrysAlisPro GRAL, systematic absences, Laue statistics, each individual crystal, E statistics, and chemical/packing plausibility.
- Keep subgroup/lower-symmetry branches when forbidden reflections are strong, crystals disagree, the metric symmetry is higher than intensity symmetry, or a higher-symmetry model looks averaged.
- Enter a realistic formula and Z. A nonexistent heavy element or a missing real heavy element can damage solution; placeholder `UNIT C H N O` counts are unacceptable.
- Estimate Z' and the expected number of independent non-H sites so direct methods do not retain hundreds of duplicate/noise peaks for a framework that should contain tens of sites.

### Solution order for weak MicroED

1. SHELXT in plausible space groups and documented resolution branches. It is the first general choice and also supplies a space-group opinion.
2. SHELXD for large, difficult, or many-site problems; tune site count from chemistry rather than peak abundance.
3. SHELXS direct methods; increase TREF attempts when justified, inspect several ranked solutions, and test Patterson only when scattering contrast supports it.
4. Superflip followed by EDMA for a density-based alternative when completeness/resolution are sufficient.
5. `olex2.solve` charge flipping, with repeated stochastic attempts and F/E amplitude branches. It generally needs relatively complete data.

Where resolution is uncertain, compare defensible cutoffs. Assess reproducibility, sensible distances, and the expected molecular fragments or periodic connectivity. Scores and peak counts alone are insufficient.

If a connected model is missing, consider direct-space fragment searches or an explicit fixed-coordinate reference test using [the weak-data guide](weak-microed-cof-solving.md). Document selection over settings and prior exposure. Fitting a scale to the same data is a descriptive test.

## 5. Model-building and refinement ladder

Use short early cycles. `refine 4 5` runs four cycles and displays five Q peaks. Excess cycles on a knowingly incomplete model can drive it into a wrong minimum.

1. Retain only reproducible peaks that form chemically and periodically plausible fragments. Rename atom types cautiously; for ED, C/N/O assignment needs more than height.
2. Start with isotropic or shared U values and release supported coordinates. If the model diverges under Gauss-Newton, preserve the branch and use the more strongly damped Levenberg-Marquardt method temporarily.
3. Add missing non-H sites from difference maps and chemistry. Use `Ctrl+M` for the difference map, inspect both positive and negative density, and expand/grow across symmetry before judging connectivity.
4. Move to anisotropic refinement only when data/parameter ratio, convergence, and positive-definite ADPs support it. For weak COF skeletons it is often better to remain isotropic or use shared/simple U values.
5. Model defensible disorder with low parameter count. Add riding H atoms only after the non-H skeleton and atom types are stable. Do not allow automatic H addition to define uncertain MicroED connectivity.
6. Keep the weighting model comparable during early tests. Review and, if justified, update it after the atom model settles. Final refinement should use a full-matrix method and approach negligible max shift/esd.
7. Preserve a minimally restrained or unrestrained comparison. A lower R with worse geometry, collapsed rings, NPD atoms, or unstable occupancies is not improvement.

Inspect the actual Olex2 History entries and preserve inputs and logs separately. Name important branches by data, SG, cutoff, solver, scattering table, restraint level, and twin/dynamic state.

## 6. Disorder, restraints, and parameter control

For changes to atom types, hydrogen placement, PART, DFIX, twinning or solvent, use the [paired refinement review](refinement-audit.md) and [comparison sheet](../assets/refinement-comparison.md). Recheck the complete dependent model after a rollback.

A constraint fixes an exact relationship; a restraint adds weighted chemical information. Use the least restrictive instruction that stabilizes a data-supported model.

- `PART` separates mutually exclusive disorder components. Each part plus the ordered framework must be chemically sensible.
- Link two-component occupancies with FVAR when they should sum to one. Do not impose a unit sum when cleavage, vacancies, or partial loading imply otherwise.
- `EADP` exactly shares displacement parameters and is useful early or for overlapping sites; replace it with a suitable restraint when the data support separate ADPs.
- `DFIX` restrains a known distance; `DANG` restrains a 1,3 distance; `SADI` makes selected distances similar; `FLAT` restrains planarity.
- `RIGU`/`DELU` provide rigid-bond ADP restraints; `SIMU` restrains nearby Uij similarity; before considering `ISOR`, investigate non-positive-definite tensors, wrong element assignments, disorder and poor data. Retain an unrestrained comparison.
- Olex2-specific `RRINGS`, `TRIA`, `ANGLE`, `DIANG`, `ADPUEQ`, and `ADPVOL` require `olex2.refine` or may generate compatible lower-level restraints. Record engine-specific instructions when switching to SHELXL because unsupported Olex2 instructions may be retained but ignored.
- Split sites only where residual density and a coherent alternative geometry exist. Start split components isotropically, link occupancies, and check contacts/periodic connectivity after every short cycle.
- For a preliminary COF skeleton, favor shared isotropic U or a few physically motivated restraints over per-atom anisotropic/disorder parameters that the reflection count cannot support.

## 7. Twinning and multi-crystal distinctions

Twinning combines domains in one diffraction experiment. Multi-crystal merging combines separate experiments after proving a common phase and indexing relation. Never use TWIN/BASF to represent a Proffit Merge, and never concatenate crystals as an HKLF5 twin file.

Warning signs include split/unindexed spots, ambiguous cells, metric symmetry higher than intensity symmetry, incompatible absences, unusually low E-statistics, failed solution, and systematic groups of bad reflections.

- For merohedral or pseudo-merohedral twinning, test Olex2's 2-fold/all/spherical/angle-axis searches and independently derived CrysAlisPro matrices. Add the defensible `TWIN` matrix and refine `BASF` against HKLF4.
- A twin fraction indistinguishable from zero provides no positive evidence for that component. Inspect uncertainties, parameter dependence, domain-label conventions and maps. Do not accept unphysical fractions.
- For SHELXL treatment of non-merohedral overlaps, use a verified multi-domain integration export with component identifiers, the appropriate HKLF 5, MERG and BASF settings for that file and version. Never invent component assignments from a merged table.
- Keep an untwinned comparison branch and check which combinations of twin laws the installed engine supports.

## 8. Maps, reflection diagnostics, and omission policy

Use `Info > Reflection Statistics` to inspect Wilson/E statistics, cumulative intensity, absences, completeness, I/sigma, CC1/2, Rmerge, scale/R1 versus resolution, Fobs/Fcalc, normal probability, and residual distribution. For MicroED, interpret X-ray-derived ideal thresholds cautiously and compare documented branches.

- Use difference and 2Fo-Fc maps at a meaningful contour level. Very low levels reveal noise, not hidden atoms.
- Track R1 strong/all, wR2, GooF, mean/max shift, data/parameter ratio, NPD/implausible U, restraints, occupancy correlations, and residual peak locations together.
- Diagnose sudden shell/frame changes upstream in CrysAlisPro. A resolution cutoff is defensible when outer shells cease to contribute stable connected density, not merely when one conventional statistic crosses an X-ray threshold.

Reflection omission policy:

1. Investigate outliers at the frame and integration stages before excluding anything.
2. Require documented experimental evidence. An isolated extreme model residual by itself is only a reason to investigate.
3. Never use the GUI's bulk error/esd OMIT as an automatic MicroED cleaning step.
4. Record hkl, reason, before/after statistics and maps; keep a no-OMIT branch and prefer fixing integration, twin law, symmetry, scale, damage, or model error.
5. If anomalies cluster by frame, detector area or hkl class, diagnose a global problem before considering individual exclusions.

## 9. Porous frameworks, solvent, and interpenetration

- Grow/pack the structure through symmetry before declaring a net or linkage complete. A visually crowded cell is not proof of interpenetration.
- Demonstrate interpenetration through chemically valid periodic components and a consistent embedding. Cross-check with maps, individual crystals, PXRD, porosity, and literature only as supporting evidence.
- Explicitly model identifiable guests at supported occupancy. For unresolved pores, solvent masking is a last resort and can erase or distort framework/guest density if applied too early.
- Olex2 masking estimates missing cavity contributions. Low-angle gaps are especially problematic in MicroED. Preserve an unmasked branch and state the scattering model and limitations. Do not infer ED guest counts from X-ray mask electron totals.
- An external complex structure-factor contribution via SHELXL ABIN is distinct from running a mask or SQUEEZE. Keep a matched no-contribution branch. Document its grid, origin, excluded region, scattering convention, fitted scale and linked FVAR. Transform phases consistently when shifting origins. Never translate an empirical pore term directly into guest identity, occupancy, electron count or a measured void volume.
- Test mutually exclusive local structures separately. A coherent occupancy-weighted mean of complex F for an average Bragg structure differs from combining domain intensities under a twin model. Record which physical assumption is used. Inspect diffuse scattering where present. See [periodic connectivity and reflection checks](ed-evidence.md).

## 10. CrystalX experimental branch

Check the version and documented scope before use. A reported workflow is

`SHELXT coarse peaks -> CrystalX Heavy -> SHELXL -> CrystalX Hydro -> HFIX/AFIX -> SHELXL -> PLATON/checkCIF`

Use it only when:

- SHELXT or another method has produced a coherent coarse peak set;
- expected elements/SFAC and symmetry are credible;
- the structure is not being delegated to the model because of unresolved disorder;
- predictions and top-k confidence files can be retained as provenance.

The published validation covers experimental X-ray data and excludes disordered structures. Keep CrystalX outside the default MicroED workflow. For ED, transfer the single-site comparison below, with a conventional interpretation and electron scattering. A classifier cannot validate phases, topology or a twin law. Do not upload unpublished structures to a demonstration service without authorization.

For an ordered, chemically constrained subproblem, use the [optional offline comparison](pxrd-crosscheck.md#可选的-crystalx-复核步骤). Verify the full peak list and distinguish the top class from any element-coverage override. Keep a chemistry-only control with exactly the same candidate elements as the assisted branch. A high conditional score cannot exclude elements omitted from SFAC.

1. Archive the typed and untyped inputs, peak order, site labels, symmetry, program and weight versions, and top-k files. Heavy assigns non-H element labels to an existing peak set. Predictions on a RES alone have no reflection fit. Hydro predicts attached H counts after non-H refinement. Check the bond list, periodic contacts and metal coordination, particularly if connectivity was inferred by distance.
2. For each task separately, find the smallest difference between the two leading probabilities. If the second assignment is chemically possible, clone the top model and change only that site with its required dependents. With no model scores, identify a suspect site from the maps and chemistry and call it a manual test.
3. Compare against the conventional solution using the same reflection set and comparable refinement budgets. Check residual maps, site U, occupancy, valence, charge, H-bond geometry and independent crystals. Report ties. Riding H positions remain model-derived. Review even sites without A/B alerts. See [Zheng et al.](https://doi.org/10.1021/jacs.5c21832), [public manuscript, p. 6](https://arxiv.org/pdf/2410.13713v2) and [implementation](https://github.com/InternScience/CrystalX).

## 11. Reporting and acceptance gates

In `Work > Report`, keep the correct `.cif_od` as a metadata source and resolve every source conflict. Values typed in Report or Edit CIF Info can override source files, so do not manually replace correct reduction metadata with guesses.

For every result record:

- data/merge branch, SG/setting, resolution cutoff, Friedel treatment, solver, refiner/method, electron SFAC table, EXTI/mask/twin/dynamic settings;
- formula, Z/Z', restraints/constraints, reflections/parameters, R1 strong/all, wR2, GooF, max shift/esd, residual density, completeness and shell evidence;
- individual-data fixed-model tests, unresolved sites/disorder/guests, and whether CrystalX or a literature model contributed.

Skeleton acceptance requires reproducible periodic connectivity, chemically sensible geometry, no catastrophic contacts, stable short refinement, and comparable support from the source crystals. High R, isotropic atoms, incomplete guests, and publication alerts are allowed only when explicitly labelled preliminary. A stable R value alone does not establish topology, atom identity, interpenetration, or absolute structure.

Use ACTA/embedded HKL for a complete record when suitable, and generate a separate compatible LIST 4 structure-factor CIF for full checkCIF. Do not deposit a preliminary skeleton as CCDC-ready.

## 12. Portable project and replay

- Archive the input INS, HKL and dependencies with RES, LST, FCF and native structural CIF in a versioned folder. Inspect redirects, external paths, fixed-coordinate encodings, free variables, symmetry settings and SFAC. If an ABIN contribution is used, include the corresponding FAB. Do not edit the only project or expect hand-added CIF metadata to survive regeneration.
- Recompute once on a fresh copy when feasible. Verify hkl, Fo², σ, Fc² and statuses after matching conventions and output rounding. Confirm the application opened the intended model and reflection file, and record missing software or failed operations.
- A symmetry-expanded P1 illustration with a single orientation, simplified occupancy or omitted atoms belongs in a separate view-only folder. State every change. Never use its formula, apparent contacts, symmetry or apparent occupancy as an experimental result.
