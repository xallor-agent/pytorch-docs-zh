# Page Review R6 Round-2 Findings

## Scope and Method

- Reviewer: R6
- Assigned rows: 114 pages from `tmp/cuda_pdf/page_review/recheck/assign-reviewer-6-round2.csv`.
- Reviewed against the updated final-candidate page texts/images, the Round-2 packet `recheck/reviewer-6-round2-assigned-pages.txt`, and the corresponding English source jobs.
- Scope: translation accuracy, omissions, untranslated natural prose, awkward Chinese, terminology consistency, and unnecessary over-translation. CUDA technical correctness was not assessed.
- Page numbers are the PDF page indexes used by the assignment and `page-PPP` files, not the one-behind printed footer.
- Result: 113 PASS, 1 FAIL.

## Findings

### RC6-001 [minor] Residual translation of `Compute Capability` as “计算能力”

- Page: 108.
- Source (job 013): “As such, while the programming interface is asynchronous, the actual ability to carry out various operations concurrently will depend on the version of CUDA and the **compute capability** of the hardware being used – these details will be left to a later section of this guide (see **Compute Capabilities**).”
- Translation: “虽然编程接口是异步的，但实际能否并发执行各种操作取决于 CUDA 的版本以及所用硬件的**计算能力**；这些细节将在本指南后面的章节中讨论（参见 `Compute Capability`）。”
- Problem: The revised page correctly restores `Compute Capability` in the cross-reference, but the earlier occurrence of the same CUDA hardware-specification term remains translated as “计算能力”. This leaves an internal terminology inconsistency on the same sentence and page.
- Suggestion: Restore the first occurrence as well, for example: “……取决于 CUDA 的版本以及所用硬件的 Compute Capability；这些细节将在本指南后面的章节中讨论（参见 Compute Capability）。”

## Verification Notes

- `managed memory`: All assigned occurrences are now in English; no remaining “托管内存” was found in the 114 assigned pages.
- `Unified Memory`: All assigned occurrences are now in English; no remaining “统一内存” was found in the 114 assigned pages.
- `Compute Capability`: Restored in headings, tables, body prose, and cross-references across the assigned pages, except for the page 108 occurrence documented in RC6-001.
- Other CUDA feature names such as `CUDA Graphs`, `Cooperative Groups`, `Green Contexts`, `Locality Domains`, `Dynamic Parallelism`, `Programmatic Dependent Launch`, and `Lazy Loading` remain in English as required.
- Prior page-local defects on pages 52, 135, 138, 139, 229, 231, 232, 234, 293, and 524 are fixed in the final candidate.
- Page 595: The source file `jobs/orig/075-05-appendices-device-callable-apis-01.md` places `shfl, shfl_up, shfl_down, and shfl_xor` together inside one protected inline-code span. The English conjunction is therefore preserved source code, not untranslated prose, and is not counted as a defect. Page 595 passes re-review.

## Overall Conclusion

The Round-2 revision resolves the prior terminology and page-local findings across the assigned set except for one residual `Compute Capability` translation on page 108. All other 113 assigned pages pass translation-quality re-review.
