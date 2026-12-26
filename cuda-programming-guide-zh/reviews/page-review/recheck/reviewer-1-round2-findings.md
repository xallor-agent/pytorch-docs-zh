# Reviewer R1 Round-2 Findings

Scope: the 113 pages assigned to R1 in `tmp/cuda_pdf/page_review/recheck/assign-reviewer-1-round2.csv`, re-reviewed against the round-2 final-candidate page texts/images and the English source jobs. This report covers translation quality only; CUDA technical correctness is outside scope.

All R1 findings from round 1 that fell within this subset have been resolved in the revised candidate. In particular, the source-inline-code phrase `CUDA driver equivalent` on page 606 is correctly preserved unchanged and is not treated as an untranslated-prose defect.

### RC1-001

- Page: 400
- Severity: Major
- English source excerpt: `The registering with the according CUDA functions, see examples below, returns a CUDA graphics resource of type struct cudaGraphicsResource, which holds a CUDA device pointer or array.`
- Chinese excerpt: `使用相应的 CUDA 函数进行注册（参见下面的示例）会返回类型为 struct cudaGraphicsResource 的 CUDA Graph 形资源，其中保存 CUDA 设备指针或数组。`
- Issue: `CUDA graphics resource` means a resource used for CUDA graphics interoperability and should be rendered as `CUDA 图形资源`. The revised text changes it to `CUDA Graph 形资源`, which misidentifies a graphics resource as a CUDA Graph-related resource and creates the malformed hybrid noun `Graph 形资源`. This is a mistranslation and awkward Chinese, not merely capitalization.
- Suggested correction: `使用相应的 CUDA 函数进行注册（参见下面的示例）会返回类型为 struct cudaGraphicsResource 的 CUDA 图形资源，其中保存 CUDA 设备指针或数组。`

### RC1-002

- Page: 594
- Severity: Minor
- English source excerpt: ``Size` must be a power of 2 and less than or equal to 1024. Notes section describes extra steps needed to create tiles of size larger than 32 on hardware with Compute Capability 7.5 or lower.`
- Chinese excerpt: `Size 必须是 2 的幂，并且小于或等于 1024。Notes 一节描述了在 Compute Capability 7.5 或更低的硬件上创建大小超过 32 的 tiles 所需的额外步骤。`
- Issue: `Notes` is an ordinary English heading/reference word in running prose, not an API identifier or protected inline code. Leaving it as `Notes 一节` produces unnecessarily mixed Chinese and is inconsistent with the translated `Notes:` label on page 595 (`注意：`).
- Suggested correction: `……“注意”一节描述了在 Compute Capability 7.5 或更低的硬件上创建大小超过 32 的 tiles 所需的额外步骤。` Alternatively, use `“说明”一节` consistently if that section label is preferred.
