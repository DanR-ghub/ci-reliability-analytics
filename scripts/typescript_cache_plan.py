"""The five revisions and twenty pairs recorded before measurement."""

REVISIONS = (
    "399a95c9715b0cdf77aa8a23cf9cf557d8585b41",
    "88071f4e84b1517c58429b4e10908275824c225c",
    "61cec26cecb219188dab509a8ea80560e83018a4",
    "8e8b07711ad3896eac4b717239a20834363c34c5",
    "131c3d30c822ae044cfb5cc2dfe4cdb15fc5d6a4",
)
ORDERS = (
    ("AB", "BA", "BA", "AB"),
    ("BA", "AB", "AB", "BA"),
) * 2 + (("AB", "BA", "BA", "AB"),)

PAIRS = {}
for batch, (revision, orders) in enumerate(zip(REVISIONS, ORDERS, strict=True)):
    for position, order in enumerate(orders, start=1):
        pair_id = f"P{batch * 4 + position:02}"
        PAIRS[pair_id] = {"pair_id": pair_id, "revision": revision, "order": order}

PRACTICAL_THRESHOLD = 10.0
T_CRITICAL_DF_4 = 2.776445105
