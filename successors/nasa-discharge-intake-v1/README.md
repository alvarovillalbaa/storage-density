# NASA discharge acquisition v1: not acquired

The pre-download plan selected B0005/B0006 from the FY08Q4 package. The official
outer ZIP's central directory was acquired with a 65,557-byte HTTP range and
verified against its Content-Range and ETag. It shows that the selected nested
package requires 56,531,301 compressed bytes, above the fixed 16 MiB transfer
cap. No cell data, cycle metrics, fit or validation result was acquired here.

The [plan](acquisition-plan.json), [directory](outer-directory.json) and raw
central directory remain immutable evidence of this resource exclusion. A
separate successor may select an equivalently scoped smaller package before
seeing any measured values. This version must not silently replace its cells
or expand its resource cap. The complete 200 MB outer archive was not downloaded.
