# Claim index — CancelOffer

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:167-169; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_required_fields_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:168; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_offer_sequence_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `src/libxrpl/protocol/TxFormats.cpp:36,41; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_common_required_rejected` | format_rejected (modelling label, no TER) | verified |
| C4 | `src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_optional_fields_absent_ok` | format ok | verified |
| C5 | `include/xrpl/protocol/detail/transactions.macro:165; src/libxrpl/protocol/Permissions.cpp:158-160; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_no_amendment_never_disabled` | tesSUCCESS, no temDISABLED | verified |
| C6 | `src/xrpld/app/tx/detail/CancelOffer.h:38-45; src/xrpld/app/tx/detail/Transactor.h:375-379`; `gate_check_extra_features_base_true` | true, no second gate | verified |
| C7 | `src/xrpld/app/tx/detail/CancelOffer.h:38-45; src/xrpld/app/tx/detail/Transactor.cpp:302-306`; `flags_zero_pass_base_mask` | tesSUCCESS | verified |
| C8 | `include/xrpl/protocol/TxFlags.h:60-63`; `flags_canonical_sig_pass` | tesSUCCESS | verified |
| C9 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_universal_both_pass_with_batch` | tesSUCCESS | verified |
| C10 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C11 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid` | temINVALID_FLAG | verified |
| C12 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_nonuniversal_high_bit_invalid` | temINVALID_FLAG | verified |
| C13 | `src/xrpld/app/tx/detail/CancelOffer.cpp:31-35; include/xrpl/protocol/STObject.h:1051-1056`; `preflight_offer_sequence_zero_bad_sequence` | temBAD_SEQUENCE | verified |
| C14 | `src/xrpld/app/tx/detail/CancelOffer.cpp:31-37`; `preflight_offer_sequence_one_passes` | tesSUCCESS | verified |
| C15 | `src/xrpld/app/tx/detail/CancelOffer.cpp:31-37`; `preflight_offer_sequence_max_passes` | tesSUCCESS | verified |
| C16 | `src/xrpld/app/tx/detail/CancelOffer.cpp:28-38`; `preflight_reads_no_ledger_state` | tesSUCCESS for every nonzero value | verified |
| C17 | `src/xrpld/app/tx/detail/CancelOffer.cpp:45-50`; `preclaim_no_account_ter_no_account` | terNO_ACCOUNT | verified |
| C18 | `src/xrpld/app/tx/detail/CancelOffer.cpp:45-57`; `preclaim_no_account_precedes_sequence_bound` | terNO_ACCOUNT, bound not reached | verified |
| C19 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-57`; `preclaim_offer_sequence_equal_account_sequence_rejected` | temBAD_SEQUENCE | verified |
| C20 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-57`; `preclaim_offer_sequence_one_above_rejected` | temBAD_SEQUENCE | verified |
| C21 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-57`; `preclaim_offer_sequence_far_future_rejected` | temBAD_SEQUENCE | verified |
| C22 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-59`; `preclaim_offer_sequence_one_below_passes` | tesSUCCESS (strict bound) | verified |
| C23 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-59`; `preclaim_smallest_passing_pair` | tesSUCCESS at 2/1; temBAD_SEQUENCE at 1/1 | verified |
| C24 | `src/xrpld/app/tx/detail/CancelOffer.cpp:31-35,52-59`; `preclaim_zero_offer_sequence_passes_preclaim_alone` | tesSUCCESS in preclaim alone | verified |
| C25 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-57`; `preclaim_zero_account_zero_offer_rejected` | temBAD_SEQUENCE | verified |
| C26 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-59`; `preclaim_max_account_sequence_bounds` | tesSUCCESS at max-1; temBAD_SEQUENCE at max | verified |
| C27 | `src/xrpld/app/tx/detail/CancelOffer.cpp:45-59`; `preclaim_past_nonexistent_sequence_passes` | tesSUCCESS, existence unchecked | verified |
| C28 | `src/xrpld/app/tx/detail/CancelOffer.cpp:73-80`; `apply_absent_offer_success_no_effects` | tesSUCCESS, no effects | verified |
| C29 | `src/xrpld/app/tx/detail/CancelOffer.cpp:79-80`; `apply_absent_offer_repeat_success` | tesSUCCESS twice, no effects | verified |
| C30 | `src/xrpld/app/tx/detail/CancelOffer.cpp:73; src/libxrpl/protocol/Indexes.cpp:275-279`; `apply_other_account_same_sequence_untouched` | tesSUCCESS, other entry untouched | verified |
| C31 | `src/xrpld/app/tx/detail/CancelOffer.cpp:73-80`; `apply_own_absent_other_sequence_untouched` | tesSUCCESS, no effects | verified |
| C32 | `src/xrpld/app/tx/detail/CancelOffer.cpp:69-71`; `apply_no_account_tef_internal` | tefINTERNAL | verified |
| C33 | `src/xrpld/app/tx/detail/CancelOffer.cpp:69-76`; `apply_no_account_precedes_offer_peek` | tefINTERNAL, no deletion | verified |
| C34 | `src/xrpld/app/tx/detail/CancelOffer.cpp:73-77; src/libxrpl/ledger/View.cpp:1936-1979`; `apply_present_offer_deleted_effects_order` | tesSUCCESS, erase last | verified |
| C35 | `src/libxrpl/ledger/View.cpp:1928-1929`; `delete_null_offer_success_no_effects` | tesSUCCESS, no effects | verified |
| C36 | `src/libxrpl/ledger/View.cpp:1936-1943`; `delete_owner_dir_failure_tef_bad_ledger` | tefBAD_LEDGER, no effects | verified |
| C37 | `src/libxrpl/ledger/View.cpp:1936-1952`; `delete_book_dir_failure_after_owner_removed` | tefBAD_LEDGER, owner effect kept | verified |
| C38 | `src/libxrpl/ledger/View.cpp:1954-1973`; `delete_no_additional_books_skips_loop` | no additional-book effects | verified |
| C39 | `src/libxrpl/ledger/View.cpp:1954-1975`; `delete_one_additional_book_removed` | additional book removed before count | verified |
| C40 | `src/libxrpl/ledger/View.cpp:1960-1973`; `delete_two_additional_books_in_order` | array order preserved | verified |
| C41 | `src/libxrpl/ledger/View.cpp:1967-1971`; `delete_additional_book_first_failure` | tefBAD_LEDGER | verified |
| C42 | `src/libxrpl/ledger/View.cpp:1962-1971`; `delete_additional_book_second_failure` | tefBAD_LEDGER, first effect kept | verified |
| C43 | `src/libxrpl/ledger/View.cpp:1975; src/libxrpl/ledger/View.cpp:1110-1126`; `delete_owner_count_decremented_by_one` | owner count -1 exactly | verified |
| C44 | `src/libxrpl/ledger/View.cpp:1117-1118,1975-1979`; `delete_owner_account_absent_count_noop_still_erases` | tesSUCCESS, count no-op, erased | verified |
| C45 | `src/libxrpl/ledger/View.cpp:1975-1979`; `delete_erase_is_last_effect` | erase last | verified |
| C46 | `src/libxrpl/ledger/View.cpp:1936-1979`; `delete_failure_paths_never_erase_or_decrement` | no erase, count unchanged | verified |
| C47 | `src/xrpld/app/tx/detail/CancelOffer.cpp:65-81; src/libxrpl/ledger/View.cpp:1926-1980`; `apply_present_offer_no_transfer_effect` | no transfer effect | verified |
| C48 | `include/xrpl/protocol/detail/transactions.macro:168; src/xrpld/app/tx/detail/Transactor.h:425-429`; `flow_format_rejected_precedes_flags_and_preflight` | format_rejected | verified |
| C49 | `src/xrpld/app/tx/detail/Transactor.h:425-429; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flow_invalid_flag_precedes_own_preflight_zero` | temINVALID_FLAG | verified |
| C50 | `src/xrpld/app/tx/detail/Transactor.h:425-429; src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flow_inner_batch_without_feature_precedes_zero` | temINVALID_FLAG | verified |
| C51 | `src/xrpld/app/tx/detail/CancelOffer.cpp:31-35; src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `flow_own_preflight_zero_precedes_preclaim` | temBAD_SEQUENCE | verified |
| C52 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `flow_generic_preclaim_failure_passthrough` | generic result passthrough | verified |
| C53 | `src/xrpld/app/tx/detail/CancelOffer.cpp:52-57,73-76`; `flow_preclaim_future_sequence_blocks_delete` | temBAD_SEQUENCE, no deletion | verified |
| C54 | `src/xrpld/app/tx/detail/CancelOffer.cpp:45-50,73-76`; `flow_no_account_blocks_delete` | terNO_ACCOUNT, no deletion | verified |
| C55 | `src/xrpld/app/tx/detail/CancelOffer.cpp:28-81; src/libxrpl/ledger/View.cpp:1936-1979`; `flow_full_success_deletes_own_offer` | tesSUCCESS, erase last | verified |
| C56 | `src/xrpld/app/tx/detail/CancelOffer.cpp:28-81`; `flow_full_absent_offer_success_no_effects` | tesSUCCESS, no effects | verified |
| C57 | `src/xrpld/app/tx/detail/CancelOffer.cpp:73; src/libxrpl/protocol/Indexes.cpp:275-279`; `flow_other_account_offer_never_deleted` | tesSUCCESS, no effects | verified |
| C58 | `src/xrpld/app/tx/detail/CancelOffer.cpp:65-81; src/libxrpl/ledger/View.cpp:1926-1980`; `never_creates_offer_or_account` | no creation effect | verified |
