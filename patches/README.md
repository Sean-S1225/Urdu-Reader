# Native Urdu support

Apply [urdu.patch](urdu.patch) to [Yomitan at 93f66dd](https://github.com/yomidevs/yomitan/tree/93f66dd291bf3ed82a8841ed3cc8bc12c7141f0b). This is a source diff of the local prototype through 33c71db from 16 December 2026. It includes Urdu registration, recommended settings, spelling normalization, single-step morphology, scanner changes and tests.

Copyright © Yomitan Authors. The patch uses the upstream [GNU GPL version 3 or later](COPYING). No upstream submission has been made.

## Add Hindi alongside Urdu

Apply [hindi.patch](hindi.patch) **after** urdu.patch on the same base. This second diff is the Hindi change from the local Urdu prototype through 7c3010c (16 December 2026). If the checkout is already at 33c71db, apply only the Hindi patch. Both patches use the same upstream [GPL v3 or later](COPYING). The Hindi build retains the Urdu descriptor and extends shared word scanning to cover Devanagari marks. See [Hindi setup and tests](../docs/hindi.md).
