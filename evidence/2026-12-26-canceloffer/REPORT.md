# CancelOffer — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation below was taken
from a local checkout of that commit with `grep -n` / direct reading; no other source was used for line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The accompanying
harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream code, and observes no ledger.
It mirrors branch order only. Section A8 separates what is source-proven, what is only modelled, and what is unproven / not
executed. This topic is thin: the transactor is three short functions over one required field, so the case count is reached through
gate, flag, format, boundary, namespace, directory-branch, and ordering permutations of the branches the source actually contains,
never through invented branches.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttOFFER_CANCEL`, numeric type 8, handled by class `OfferCancel`
  (`include/xrpl/protocol/detail/transactions.macro:163`), which is an alias for `CancelOffer`
  (`src/xrpld/app/tx/detail/CancelOffer.h:48`). The macro comment states the type cancels existing offers to trade one asset for
  another (`include/xrpl/protocol/detail/transactions.macro:159`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable` (`include/xrpl/protocol/detail/transactions.macro:164`), gives it
  amendment `uint256{}` (`include/xrpl/protocol/detail/transactions.macro:165`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:166`).
- [FAKTA] The type-specific format lists exactly one field, `sfOfferSequence` with `soeREQUIRED`, and no optional type-specific
  field (`include/xrpl/protocol/detail/transactions.macro:167-169`).
- [FAKTA] `sfOfferSequence` is UINT32 code 25 (`include/xrpl/protocol/detail/sfields.macro:93`).
- [FAKTA] The common fields shared by all transaction formats are added to the type-specific fields
  (`src/libxrpl/protocol/TxFormats.cpp:58-60`): required `sfTransactionType`, `sfAccount`, `sfSequence`, `sfFee`, and
  `sfSigningPubKey`, and optional `sfFlags`, `sfSourceTag`, `sfPreviousTxnID`, `sfLastLedgerSequence`, `sfAccountTxnID`,
  `sfOperationLimit`, `sfMemos`, `sfTicketSequence`, `sfTxnSignature`, `sfSigners`, `sfNetworkID`, and `sfDelegate`
  (`src/libxrpl/protocol/TxFormats.cpp:32-50`).
- [FAKTA] Common field codes include `sfTransactionType` UINT16 code 2 (`include/xrpl/protocol/detail/sfields.macro:51`), `sfFlags`
  UINT32 code 2 and `sfSourceTag` UINT32 code 3 and `sfSequence` UINT32 code 4 (`include/xrpl/protocol/detail/sfields.macro:68-70`),
  `sfNetworkID` UINT32 code 1 (`include/xrpl/protocol/detail/sfields.macro:67`), `sfLastLedgerSequence` UINT32 code 27
  (`include/xrpl/protocol/detail/sfields.macro:95`), `sfOperationLimit` UINT32 code 29
  (`include/xrpl/protocol/detail/sfields.macro:97`), and `sfTicketSequence` UINT32 code 41
  (`include/xrpl/protocol/detail/sfields.macro:109`).
- [FAKTA] Further common codes: `sfPreviousTxnID` UINT256 code 5 (`include/xrpl/protocol/detail/sfields.macro:189`),
  `sfAccountTxnID` UINT256 code 9 (`include/xrpl/protocol/detail/sfields.macro:193`), `sfFee` AMOUNT code 8
  (`include/xrpl/protocol/detail/sfields.macro:259`), `sfSigningPubKey` VL code 3 and `sfTxnSignature` VL code 4
  (`include/xrpl/protocol/detail/sfields.macro:291-292`), `sfAccount` ACCOUNT code 1 and `sfDelegate` ACCOUNT code 12
  (`include/xrpl/protocol/detail/sfields.macro:324`, `include/xrpl/protocol/detail/sfields.macro:335`), `sfSigners` ARRAY code 3
  (`include/xrpl/protocol/detail/sfields.macro:420`), and `sfMemos` ARRAY code 9 (`include/xrpl/protocol/detail/sfields.macro:426`).
- [ANALISIS] There is no destination, amount, asset, price, expiration, or domain field in this transaction's format: the caller
  names only a sequence number, and everything else about the offer is read from the stored entry. A caller therefore cannot express
  "cancel only if the terms still match" in this transaction.
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a missing
  required field, including `sfOfferSequence`, is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] There is no feature gate for this type. The amendment slot is `uint256{}`
  (`include/xrpl/protocol/detail/transactions.macro:165`); the feature map is built from that slot
  (`src/libxrpl/protocol/Permissions.cpp:33-36`), and `getTxFeature` returns no feature when the stored value is `uint256{}`
  (`src/libxrpl/protocol/Permissions.cpp:158-160`). Generic preflight returns `temDISABLED` only when a feature exists and is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), so that return cannot fire for this type.
- [FAKTA] Neither transactor file reads any feature or fix amendment: the header declares only the constructor, `preflight`,
  `preclaim`, and `doApply` (`src/xrpld/app/tx/detail/CancelOffer.h:34-45`), and the implementation contains no `feature` or `fix`
  reference (`src/xrpld/app/tx/detail/CancelOffer.cpp:28-81`). There are therefore no fix amendments to report for this transactor,
  in `doApply` or elsewhere.
- [ANALISIS] The one amendment-adjacent behaviour nearby is generic, not type-specific: delegation is permitted for this type
  (`include/xrpl/protocol/detail/transactions.macro:164`), and the generic delegation check allows delegation for a type with no
  required amendment regardless of the delegate fix state (`src/libxrpl/protocol/Permissions.cpp:182-188`). The harness does not
  model delegation execution (A8).
- [FAKTA] The transactor defines no `checkExtraFeatures` override, so the base implementation returning `true` applies
  (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type. Generic preflight order
  is feature, extra features, `preflight1`, the transactor's own `preflight`, `preflight2`, then `preflightSigValidated`
  (`src/xrpld/app/tx/detail/Transactor.h:416-434`).
- [FAKTA] The transactor also defines no `getFlagsMask` override (its header declares only `preflight`, `preclaim`, and `doApply`,
  `src/xrpld/app/tx/detail/CancelOffer.h:38-45`), so the base mask applies: `tfUniversalMask`
  (`src/xrpld/app/tx/detail/Transactor.cpp:302-306`), where `tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn` and
  `tfUniversalMask` is `~tfUniversal` (`include/xrpl/protocol/TxFlags.h:60-63`).
- [ANALISIS] No transaction-specific flag bit is therefore permitted: the only flag bits that can pass the mask are the two
  universal bits.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the mask evaluates to `0x3FFFFFFF`; flags `0x00000001`, `0x20000000`, and
  `0xFFFFFFFF` intersect the mask, while `0x00000000`, `0x80000000`, `0x40000000`, and `0xC0000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`). Separately, `preflight1` returns `temINVALID_FLAG` when `tfInnerBatchTxn` is set
  but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`), and returns `temMALFORMED` when
  `sfTicketSequence` is present but `featureTicketBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:168-172`).
- [ANALISIS] Those two generic checks are the only amendment-sensitive outcomes reachable around this type, and both are properties
  of the common fields, not of `sfOfferSequence`. The harness models the inner-batch flag check; it does not model the ticket-field
  check (A8).
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/CancelOffer.h:32`) and derives directly from
  `Transactor` (`src/xrpld/app/tx/detail/CancelOffer.h:29`).
- [FAKTA] `noPriv` is privilege value `0x0000`, meaning the transaction can perform none of the enumerated privileged operations
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:68-70`).
- [FAKTA] The ledger entry it can delete is `ltOFFER`, code `0x006f` (`include/xrpl/protocol/detail/ledger_entries.macro:245`), with
  required `sfAccount`, `sfSequence`, `sfTakerPays`, `sfTakerGets`, `sfBookDirectory`, `sfBookNode`, `sfOwnerNode`,
  `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`, and optional `sfExpiration`, `sfDomainID`, and `sfAdditionalBooks`
  (`include/xrpl/protocol/detail/ledger_entries.macro:246-257`).
- [FAKTA] Offer-entry field codes include `sfExpiration` UINT32 code 10 (`include/xrpl/protocol/detail/sfields.macro:76`),
  `sfBookNode` UINT64 code 3 and `sfOwnerNode` UINT64 code 4 (`include/xrpl/protocol/detail/sfields.macro:141-142`),
  `sfBookDirectory` UINT256 code 16 (`include/xrpl/protocol/detail/sfields.macro:202`), `sfDomainID` UINT256 code 34
  (`include/xrpl/protocol/detail/sfields.macro:220`), `sfTakerPays` AMOUNT code 4 and `sfTakerGets` AMOUNT code 5
  (`include/xrpl/protocol/detail/sfields.macro:255-256`), and `sfAdditionalBooks` ARRAY code 13
  (`include/xrpl/protocol/detail/sfields.macro:430`).
- [FAKTA] The entry key is `keylet::offer(id, seq)`, hashing the account and sequence under the OFFER namespace into an `ltOFFER`
  key (`src/libxrpl/protocol/Indexes.cpp:275-279`). Identity is therefore the pair (account, sequence); there is no separate owner
  field check in this transactor.

## A2. Preflight (own)

- [FAKTA] `CancelOffer::preflight` has exactly one check: if `ctx.tx[sfOfferSequence]` is falsy it logs "missing sequence" and
  returns `temBAD_SEQUENCE` (`src/xrpld/app/tx/detail/CancelOffer.cpp:29-35`); otherwise it returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:37`).
- [FAKTA] The field is read through the typed-field accessor, which returns the field's value type
  (`include/xrpl/protocol/STObject.h:1051-1056`); for this UINT32 field (`include/xrpl/protocol/detail/sfields.macro:93`) the value
  is a `uint32_t`, so the falsy test fires exactly when the value is 0. The optional-field accessor that would distinguish absence
  is the `~` form (`include/xrpl/protocol/STObject.h:1058-1063`), which this transactor does not use.
- [ANALISIS] Despite the log wording, own preflight is a zero-value check, not a presence check: presence is already enforced by the
  required format field (A1), and a present value of 0 is the only input this check rejects. Values 1 and 4294967295 both pass own
  preflight.
- [FAKTA] Own preflight reads no ledger state, no account entry, and no stored offer
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:28-38`).
- [ANALISIS] Ordering around own preflight is generic: an invalid flag is reported before the zero check, because `preflight1` runs
  before the transactor's own `preflight` (`src/xrpld/app/tx/detail/Transactor.h:425-429`), and the zero check is reported before
  any preclaim outcome, because preflight as a whole precedes preclaim dispatch (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).

## A3. Preclaim: account and the sequence bound

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence-proxy, prior-transaction/last-ledger, and
  signature checks, then fee and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every cancel-specific outcome below; the harness models that ordering
  with a passthrough but does not reimplement those generic checks.
- [FAKTA] Step 1: the account entry named by `sfAccount` is read; if absent, the result is `terNO_ACCOUNT`
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:45-50`). This precedes the sequence bound.
- [FAKTA] Step 2: if the account entry's `sfSequence` is less than or equal to `sfOfferSequence`, the result is `temBAD_SEQUENCE`
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:52-57`). Otherwise preclaim returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:59`).
- [ANALISIS] The bound is strict in one direction only: the offer sequence must be strictly below the account's current sequence.
  Equality is rejected, so the sequence the account will use next (or is using for this transaction's own ordering) can never name a
  cancellable offer, and any future sequence is rejected with the same code.
- [ESTIMASI] With account sequence 10, offer sequences 1 through 9 pass the bound, 10 and 11 are rejected, and 4294967295 is
  rejected. With account sequence 4294967295, offer sequence 4294967294 passes and 4294967295 is rejected. With account sequence 1,
  no nonzero offer sequence passes; with account sequence 0, offer sequence 0 is rejected by equality even before the preflight zero
  check is considered.
- [ANALISIS] Preclaim alone would pass offer sequence 0 for any account sequence above 0; only own preflight (A2) rejects 0. The two
  `temBAD_SEQUENCE` returns are therefore distinguishable only by stage, not by code.
- [FAKTA] Preclaim does not read the stored offer at all: it reads only the account entry
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:45-59`). A past sequence naming no stored offer, an already-cancelled offer, or a
  sequence that never created an offer all pass preclaim identically.
- [ANALISIS] Existence is thus never a preclaim condition for this type; there is no "offer not found" result code in either stage
  (A4).
- [FAKTA] The upstream test suite exercises this bound directly: cancelling at the account's current sequence and at
  current-plus-one both give `temBAD_SEQUENCE`, while cancelling at a past sequence succeeds
  (`src/test/app/Offer_test.cpp:1638-1644`).

## A4. Apply: namespace, absent offer, present offer

- [FAKTA] `doApply` re-reads `sfOfferSequence`, then reads the account entry; if absent it returns `tefINTERNAL`, a line the source
  marks `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/CancelOffer.cpp:67-71`). This precedes the offer peek.
- [FAKTA] It then peeks `keylet::offer(account_, offerSequence)` (`src/xrpld/app/tx/detail/CancelOffer.cpp:73`), where `account_` is
  the transaction account and the key hashes account and sequence together (`src/libxrpl/protocol/Indexes.cpp:275-279`).
- [ANALISIS] The peek is confined to the caller's own sequence namespace. An offer stored under another account at the same sequence
  number has a different key and is never seen, so this transaction cannot cancel another account's offer by naming its sequence;
  there is no owner-mismatch error because the mismatch is unrepresentable in the key.
- [FAKTA] If the peek finds an entry, `doApply` returns the result of `offerDelete` on it directly
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:73-77`); the deletion result, success or failure, is the transaction result.
- [FAKTA] If the peek finds nothing, `doApply` logs that the offer can't be found and returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:79-80`).
- [ANALISIS] Cancelling an absent offer is therefore a successful no-op, and repeating the same cancellation succeeds again with no
  effects. The result code does not distinguish "deleted" from "was already gone"; only ledger state and metadata do.
- [FAKTA] The upstream test suite exercises the present-offer path: an offer created at a known sequence is removed by `OfferCancel`
  naming that sequence, and the account sequence advances past it (`src/test/app/Offer_test.cpp:186-196`).
- [ANALISIS] Negative space at this stage: `doApply` itself writes nothing. It does not modify the account entry, does not touch any
  book directory, does not adjust any count, and does not transfer value; every write on the success path happens inside
  `offerDelete` (A5).

## A5. Apply: the offerDelete helper

- [FAKTA] `offerDelete` is declared in the ledger view header (`include/xrpl/ledger/View.h:883`) and defined in the view
  implementation (`src/libxrpl/ledger/View.cpp:1925-1926`). A null entry returns `tesSUCCESS` immediately
  (`src/libxrpl/ledger/View.cpp:1928-1929`), although `doApply` only calls it with a peeked entry
  (`src/xrpld/app/tx/detail/CancelOffer.cpp:73-76`).
- [FAKTA] The helper takes the offer index from the entry key and the owner from the entry's `sfAccount`, and reads the book
  directory from `sfBookDirectory` (`src/libxrpl/ledger/View.cpp:1930-1934`).
- [ANALISIS] The owner used for directory and count work comes from the stored entry, not from the transaction. On the path
  reachable from this transactor the two coincide, because the entry was found under the caller's own key (A4); the helper itself
  does not check that they match.
- [FAKTA] Step 1: the offer is removed from the owner's directory at `sfOwnerNode`; failure returns `tefBAD_LEDGER`, marked
  `LCOV_EXCL_LINE` (`src/libxrpl/ledger/View.cpp:1936-1943`).
- [FAKTA] Step 2: the offer is removed from the book directory page at `sfBookNode`; failure returns `tefBAD_LEDGER`, also
  `LCOV_EXCL_LINE` (`src/libxrpl/ledger/View.cpp:1945-1952`).
- [FAKTA] Step 3: only if `sfAdditionalBooks` is present, each additional book directory in the array is removed in array order,
  reading `sfBookDirectory` and `sfBookNode` from each element; any failure returns `tefBAD_LEDGER`, `LCOV_EXCL_LINE`
  (`src/libxrpl/ledger/View.cpp:1954-1973`). An assertion states such an offer should be a hybrid domain offer, flagged `lsfHybrid`
  with `sfDomainID` present (`src/libxrpl/ledger/View.cpp:1956-1958`).
- [ANALISIS] The additional-books loop is the only iteration in the whole cancellation path, and its length is a property of the
  stored entry, not of the transaction. A plain offer takes no loop iterations; the assertion is not a result-code branch, so the
  harness models the loop without modelling assertion failure (A8).
- [FAKTA] Step 4: the owner count is adjusted by -1 against the peeked owner account entry (`src/libxrpl/ledger/View.cpp:1975`).
  Step 5: the offer entry is erased, and the helper returns `tesSUCCESS` (`src/libxrpl/ledger/View.cpp:1977-1979`).
- [FAKTA] The count helper returns silently, changing nothing, when the account entry passed to it is null; otherwise it confines
  the adjusted count, records the change, writes `sfOwnerCount`, and updates the entry (`src/libxrpl/ledger/View.cpp:1110-1126`).
  `sfOwnerCount` is UINT32 code 13 (`include/xrpl/protocol/detail/sfields.macro:79`).
- [ANALISIS] Two consequences follow. First, the decrement is exactly one per deleted offer, independent of the offer's size, terms,
  expiration, or book count. Second, if the owner account entry cannot be peeked at that point, deletion still proceeds to erase and
  succeed with no count change; that path is modelled, not observed (A8).
- [ESTIMASI] Owner-count examples under the modelled rule: a count of 3 becomes 2, a count of 1 becomes 0, and an absent owner entry
  leaves the count untouched while the offer is still erased.
- [ANALISIS] Failure ordering inside the helper is observable in the modelled effect list: owner-directory failure records no
  removal, book-directory failure keeps the owner removal, and an additional-book failure keeps every removal before it. No failure
  path erases the entry or decrements the count, because both happen after every directory removal. Whether partial removals persist
  after a `tefBAD_LEDGER` return is a property of the surrounding apply machinery, which this pack does not model (A8).
- [ANALISIS] Negative space in the helper: it never credits or debits any balance, never returns the offered assets (an offer holds
  no escrowed balance to return), never rewrites the offer's terms, and never deletes the account, a trust line, or a directory page
  object itself; it removes directory references, adjusts one count, and erases one entry.

## A6. Ordering composition

- [ANALISIS] The complete modelled order is: format construction; the absent feature gate and base extra-feature check; generic flag
  checks; own preflight zero check; generic preclaim passthrough; own preclaim account and bound checks; `doApply` account re-read;
  own-namespace offer peek; then, only if present, owner directory, book directory, additional books in order, owner count, erase.
  Each stage's failure masks every later stage.
- [ANALISIS] Three distinct conditions share `temBAD_SEQUENCE` across two stages: offer sequence 0 in preflight (A2), and offer
  sequence equal to or above the account sequence in preclaim (A3). A caller seeing only the code cannot tell which fired; the stage
  is recoverable only from the inputs.
- [ANALISIS] Two distinct conditions share `tesSUCCESS` with opposite state effects: deleting a present offer, and naming an absent
  one (A4). Success therefore evidences only that the named sequence is not a live offer of the caller afterwards, not that this
  transaction removed anything.
- [ANALISIS] The namespace confinement (A4) and the bound (A3) compose into the full authorisation story of the type: a caller can
  delete at most the one offer stored under its own account at a past sequence, and every other input is either rejected by the
  bound or succeeds as a no-op. No signature, destination, or owner field in the transaction can widen that reach, because the
  format has no such field (A1).
- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`). `temMALFORMED` is -299 (`include/xrpl/protocol/TER.h:87`), and
  the tem codes then run in declaration order, with `temBAD_SEQUENCE` (`include/xrpl/protocol/TER.h:104`), `temINVALID_FLAG`
  (`include/xrpl/protocol/TER.h:111`), and `temDISABLED` (`include/xrpl/protocol/TER.h:114`) among them.
- [ESTIMASI] Counting from `temMALFORMED` at -299 in declaration order gives `temBAD_SEQUENCE` -282, `temINVALID_FLAG` -275, and
  `temDISABLED` -272; these are arithmetic on the cited declarations, not separately read constants.
- [FAKTA] `tefFAILURE` is -199 (`include/xrpl/protocol/TER.h:166`), with `tefBAD_LEDGER` (`include/xrpl/protocol/TER.h:170`) and
  `tefINTERNAL` (`include/xrpl/protocol/TER.h:173`) following in declaration order. `terRETRY` is -99
  (`include/xrpl/protocol/TER.h:214`), with `terNO_ACCOUNT` following (`include/xrpl/protocol/TER.h:217`).
- [ESTIMASI] The same counting gives `tefBAD_LEDGER` -195, `tefINTERNAL` -192, and `terNO_ACCOUNT` -96.
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field (construction rejection, no
  TER); any non-universal flag bit, or the inner-batch bit without `featureBatch` (`temINVALID_FLAG`); offer sequence 0
  (`temBAD_SEQUENCE` in own preflight); generic preclaim failure (passthrough); missing account (`terNO_ACCOUNT`); offer sequence
  equal to or above the account sequence (`temBAD_SEQUENCE` in preclaim); account entry missing again in `doApply` (`tefINTERNAL`);
  owner-directory, book-directory, or additional-book removal failure (`tefBAD_LEDGER`). No `temDISABLED` case exists for this type,
  and no not-found, wrong-owner, expired, or insufficient-reserve case exists anywhere in the path.
- [ANALISIS] The code families are as informative as the codes: every caller-input problem is a tem code, the missing-account case
  is the only ter code, and every tef code in the map indicates ledger-state inconsistency rather than a malformed request, which
  matches the `LCOV_EXCL_LINE` marks on those returns (A4, A5).

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, the absent gate, the absent fix amendments, flag mask, branch order, result codes, namespace
  confinement, directory-removal order, and the single owner-count decrement, as cited above, at the single pinned commit named at
  the top. Behaviour at any other commit is out of scope.
- Thinness [ANALISIS]: this transactor is three short functions over one required field, with no gate, no fix amendment, no optional
  field, and no arithmetic beyond one comparison and one decrement. The 58 harness cases therefore reach their count through format,
  flag, boundary (0, 1, equality, one-below, maximum), namespace (own versus another account, present versus absent),
  directory-branch (owner, book, additional books, failure position), and ordering permutations of real branches. No branch was
  invented to reach the count; where the source has no branch, the report says so instead of modelling one.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs. It does not execute
  postfiatd, does not serialize transactions, and observes no ledger, so it cannot evidence consensus, fee, signature,
  sequence-proxy, ticket, delegation, or reserve behaviour beyond the rules stated in the source. The zero-value reading of own
  preflight, the numeric TER values counted from declaration order, and all numeric examples are modelled interpretations of the
  cited code, checked for internal consistency by the harness cases, not measured on a ledger.
- Unproven / not executed: paths the source marks `LCOV_EXCL_LINE` (the `doApply` `tefINTERNAL` return and all three `tefBAD_LEDGER`
  returns) are modelled from the code text; no claim is made that upstream tests reach them. Partial-effect persistence after a
  failing directory removal, directory-page behaviour, the hybrid-offer assertion, owner-count confinement at its limits, invariant
  enforcement, and metadata contents are not analysed. The missing-required-field path produces no TER in the source; its harness
  label is a modelling label, flagged wherever it appears.
