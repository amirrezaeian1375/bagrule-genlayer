# Studio Evidence

Network: GenLayer Studio  
Date: 2026-12-06

## Current contract

- Contract address: `0xAaa1Dfb54Fe106D0eF042d614C906340B3CF5980`
- Deployment transaction: https://explorer-studio.genlayer.com/tx/0x96307d3137b60e94afeb8a8285f7bf0fad44ab4f2c100318bd27c206e6fc6e4a
- Policy registration transaction: https://explorer-studio.genlayer.com/tx/0x212a4e0a70decbcc97860db74d130eba1e546e8e87cccaaaeeb8fb2b2ac4990d
- Evaluation transaction: https://explorer-studio.genlayer.com/tx/0x59135ae66cbc51f1690f57cb984737834356dd25a69455b0cb84c9129bb75e77

All three transactions are finalized and accepted. The evaluation executed successfully and returned result ID `0`.

The stored result for `get_result(0)` has verdict `UNCLEAR`, zero published limits, and an empty supporting quote. This demonstrates a successful transaction with an unclear baggage-policy result. It does not demonstrate an `ALLOWED` or `NOT_ALLOWED` decision.

## Superseded initial attempt

The following contract was superseded and is not the current deployment:

- Contract address: `0xE1e7723A5F3D4a766c9FB719BB50D70e43e47D75`
- Deployment transaction: https://explorer-studio.genlayer.com/tx/0xcaea0dfd1d7985f7c42592dc1f552bc672bd946059d82aecbf387b6146d19a24
- Policy registration transaction: https://explorer-studio.genlayer.com/tx/0xea6aa3f0f626badf08239ceae8706ea2c6d68f5f5f6a6fa331d2155b5f6f37e1
- Evaluation attempt 1: https://explorer-studio.genlayer.com/tx/0x5bf2655001b972c9d4c7dbdcad9d14f3eb5d018320a2d55bdd28e26203ca5f07
- Evaluation attempt 2: https://explorer-studio.genlayer.com/tx/0x2468a6a1352d94ac670c6339c79bae8fa6a46e6c063e1b1cdef7109070223e69

Both evaluation attempts ended with `WEBPAGE_LOAD_FAILED`. They are recorded here for transparency and are not evidence of a successful baggage evaluation.
