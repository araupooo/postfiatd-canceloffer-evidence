#!/usr/bin/env python3
"""Synthetic branch model of CancelOffer (OfferCancel) at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
the absent feature gate and base flag mask in generic preflight, the
transactor's own preflight, generic preclaim checks, the transactor's
preclaim (account, offer-sequence bound), doApply (offer present or
absent), and the offerDelete helper (owner directory, book directory,
additional books, owner count, erase). Result strings are the TER names
used by that source; one label ("format_rejected") is a modelling label
for a path where the source produces no TER at all, and is marked as such
in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
# No getFlagsMask override: base returns tfUniversalMask = ~tfUniversal.
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

UINT32_MAX = 0xFFFFFFFF

# (field, style): the single type-specific field, then common fields.
TX_FIELDS = (
    ("sfOfferSequence", "soeREQUIRED"),
    ("sfTransactionType", "soeREQUIRED"),
    ("sfFlags", "soeOPTIONAL"),
    ("sfSourceTag", "soeOPTIONAL"),
    ("sfAccount", "soeREQUIRED"),
    ("sfSequence", "soeREQUIRED"),
    ("sfPreviousTxnID", "soeOPTIONAL"),
    ("sfLastLedgerSequence", "soeOPTIONAL"),
    ("sfAccountTxnID", "soeOPTIONAL"),
    ("sfFee", "soeREQUIRED"),
    ("sfOperationLimit", "soeOPTIONAL"),
    ("sfMemos", "soeOPTIONAL"),
    ("sfSigningPubKey", "soeREQUIRED"),
    ("sfTicketSequence", "soeOPTIONAL"),
    ("sfTxnSignature", "soeOPTIONAL"),
    ("sfSigners", "soeOPTIONAL"),
    ("sfNetworkID", "soeOPTIONAL"),
    ("sfDelegate", "soeOPTIONAL"),
)

ALL_REQUIRED = frozenset(
    name for name, style in TX_FIELDS if style == "soeREQUIRED")


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(amendment=None, enabled=False):
    """invokePreflight feature gate. This type's amendment is uint256{},
    which getTxFeature maps to no feature, so no temDISABLED can fire."""
    if amendment is not None and not enabled:
        return "temDISABLED"
    return "tesSUCCESS"


def check_extra_features():
    """No override in the transactor: the base implementation is true."""
    return True


def flag_check(flags, feature_batch=True):
    if flags & UNIVERSAL_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(offer_sequence):
    """CancelOffer::preflight: the field is read as a uint32 value, so
    the falsy test fires exactly when the value is 0."""
    if not offer_sequence:
        return "temBAD_SEQUENCE"
    return "tesSUCCESS"


def preclaim(account_exists=True, account_sequence=10, offer_sequence=5):
    """CancelOffer::preclaim in source order."""
    if not account_exists:
        return "terNO_ACCOUNT"
    if account_sequence <= offer_sequence:
        return "temBAD_SEQUENCE"
    return "tesSUCCESS"


def offer_key(account, offer_sequence):
    """keylet::offer identity: the (account, sequence) pair."""
    return (account, offer_sequence)


def offer_delete(offer_present=True, owner_dir_ok=True, book_dir_ok=True,
                 additional_books=0, additional_fail_at=None,
                 owner_account_present=True, owner_count=3):
    """offerDelete helper in source order. Returns (result, effects,
    owner_count). additional_fail_at is the 0-based index of the
    additional book whose directory removal fails, or None."""
    effects = []
    if not offer_present:
        return ("tesSUCCESS", tuple(effects), owner_count)
    if not owner_dir_ok:
        return ("tefBAD_LEDGER", tuple(effects), owner_count)
    effects.append("remove_owner_dir")
    if not book_dir_ok:
        return ("tefBAD_LEDGER", tuple(effects), owner_count)
    effects.append("remove_book_dir")
    for i in range(additional_books):
        if additional_fail_at == i:
            return ("tefBAD_LEDGER", tuple(effects), owner_count)
        effects.append("remove_additional_book_%d" % i)
    if owner_account_present:
        owner_count -= 1
        effects.append("owner_count_minus_1")
    else:
        # adjustOwnerCount returns silently on a null account entry.
        effects.append("owner_count_adjust_noop")
    effects.append("erase_offer")
    return ("tesSUCCESS", tuple(effects), owner_count)


def do_apply(account_exists=True, offers=None, account="alice",
             offer_sequence=5, **delete_kwargs):
    """CancelOffer::doApply. offers maps (account, sequence) to True for
    each stored offer; only the caller's own namespace is peeked."""
    if offers is None:
        offers = {}
    if not account_exists:
        return ("tefINTERNAL", ())
    if offer_key(account, offer_sequence) in offers:
        result, effects, _ = offer_delete(offer_present=True,
                                          **delete_kwargs)
        return (result, effects)
    return ("tesSUCCESS", ())


def apply_flow(present_fields=None, flags=0, feature_batch=True,
               offer_sequence=5, account_exists=True,
               account_sequence=10, offers=None, account="alice",
               generic_preclaim="tesSUCCESS", **delete_kwargs):
    """Full modelled order: format, gate, flags, own preflight, generic
    preclaim passthrough, own preclaim, doApply."""
    if present_fields is None:
        present_fields = ALL_REQUIRED
    if format_check(present_fields) != "format_ok":
        return ("format_rejected", ())
    result = gate()
    if result != "tesSUCCESS":
        return (result, ())
    if not check_extra_features():
        return ("temDISABLED", ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(offer_sequence)
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    result = preclaim(account_exists, account_sequence, offer_sequence)
    if result != "tesSUCCESS":
        return (result, ())
    return do_apply(account_exists, offers, account, offer_sequence,
                    **delete_kwargs)


def check(name, detail, condition):
    return {"case": name, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append
    own_offer = {offer_key("alice", 5): True}
    other_offer = {offer_key("bob", 5): True}

    # Format, gate, flags.
    add(check("format_required_fields_present",
              "sfOfferSequence plus common required fields present: "
              "format ok",
              format_check(ALL_REQUIRED) == "format_ok"))
    add(check("format_missing_offer_sequence_rejected",
              "sfOfferSequence absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfOfferSequence"})
              == "format_rejected"))
    add(check("format_missing_common_required_rejected",
              "sfAccount or sfFee absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfAccount"})
              == "format_rejected"
              and format_check(ALL_REQUIRED - {"sfFee"})
              == "format_rejected"))
    add(check("format_optional_fields_absent_ok",
              "every common optional field absent: format ok",
              format_check(ALL_REQUIRED) == "format_ok"
              and all(style != "soeREQUIRED" or name in ALL_REQUIRED
                      for name, style in TX_FIELDS)))
    add(check("gate_no_amendment_never_disabled",
              "amendment uint256{} maps to no feature: gate passes "
              "regardless of enabled state",
              gate() == "tesSUCCESS" and gate(enabled=True)
              == "tesSUCCESS"))
    add(check("gate_check_extra_features_base_true",
              "no checkExtraFeatures override: base returns true, no "
              "second gate",
              check_extra_features() is True))
    add(check("flags_zero_pass_base_mask",
              "flags=0 passes the base tfUniversalMask check",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_canonical_sig_pass",
              "tfFullyCanonicalSig alone passes the base mask check",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_universal_both_pass_with_batch",
              "both universal bits pass when featureBatch is enabled",
              flag_check(TF_UNIVERSAL, feature_batch=True)
              == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, feature_batch=False)
              == "temINVALID_FLAG"))
    add(check("flags_low_bit_invalid",
              "flags=0x00000001 and 0xFFFFFFFF -> temINVALID_FLAG",
              flag_check(0x00000001) == "temINVALID_FLAG"
              and flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))
    add(check("flags_nonuniversal_high_bit_invalid",
              "flags=0x20000000 (just below the universal bits) -> "
              "temINVALID_FLAG",
              flag_check(0x20000000) == "temINVALID_FLAG"))

    # Own preflight: the zero boundary.
    add(check("preflight_offer_sequence_zero_bad_sequence",
              "sfOfferSequence=0 is falsy as a uint32 value -> "
              "temBAD_SEQUENCE",
              own_preflight(0) == "temBAD_SEQUENCE"))
    add(check("preflight_offer_sequence_one_passes",
              "sfOfferSequence=1 passes own preflight",
              own_preflight(1) == "tesSUCCESS"))
    add(check("preflight_offer_sequence_max_passes",
              "sfOfferSequence=4294967295 passes own preflight; the "
              "bound is a preclaim matter",
              own_preflight(UINT32_MAX) == "tesSUCCESS"))
    add(check("preflight_reads_no_ledger_state",
              "own preflight outcome depends only on the value: same "
              "result for every nonzero value",
              all(own_preflight(v) == "tesSUCCESS"
                  for v in (1, 2, 5, 1000, UINT32_MAX))))

    # Preclaim: account, then the sequence bound.
    add(check("preclaim_no_account_ter_no_account",
              "account entry absent -> terNO_ACCOUNT",
              preclaim(account_exists=False) == "terNO_ACCOUNT"))
    add(check("preclaim_no_account_precedes_sequence_bound",
              "absent account plus future offer sequence -> "
              "terNO_ACCOUNT, bound not reached",
              preclaim(account_exists=False, account_sequence=10,
                       offer_sequence=99) == "terNO_ACCOUNT"))
    add(check("preclaim_offer_sequence_equal_account_sequence_rejected",
              "account sequence 10, offer sequence 10: <= fires -> "
              "temBAD_SEQUENCE",
              preclaim(account_sequence=10, offer_sequence=10)
              == "temBAD_SEQUENCE"))
    add(check("preclaim_offer_sequence_one_above_rejected",
              "account sequence 10, offer sequence 11 -> "
              "temBAD_SEQUENCE",
              preclaim(account_sequence=10, offer_sequence=11)
              == "temBAD_SEQUENCE"))
    add(check("preclaim_offer_sequence_far_future_rejected",
              "account sequence 10, offer sequence 4294967295 -> "
              "temBAD_SEQUENCE",
              preclaim(account_sequence=10, offer_sequence=UINT32_MAX)
              == "temBAD_SEQUENCE"))
    add(check("preclaim_offer_sequence_one_below_passes",
              "account sequence 10, offer sequence 9 passes (strict "
              "bound, edge inclusive below)",
              preclaim(account_sequence=10, offer_sequence=9)
              == "tesSUCCESS"))
    add(check("preclaim_smallest_passing_pair",
              "account sequence 2, offer sequence 1 passes; account "
              "sequence 1, offer sequence 1 is rejected",
              preclaim(account_sequence=2, offer_sequence=1)
              == "tesSUCCESS"
              and preclaim(account_sequence=1, offer_sequence=1)
              == "temBAD_SEQUENCE"))
    add(check("preclaim_zero_offer_sequence_passes_preclaim_alone",
              "preclaim alone: account sequence 10, offer sequence 0 "
              "passes; only own preflight rejects 0",
              preclaim(account_sequence=10, offer_sequence=0)
              == "tesSUCCESS"))
    add(check("preclaim_zero_account_zero_offer_rejected",
              "account sequence 0, offer sequence 0: equal -> "
              "temBAD_SEQUENCE",
              preclaim(account_sequence=0, offer_sequence=0)
              == "temBAD_SEQUENCE"))
    add(check("preclaim_max_account_sequence_bounds",
              "account sequence 4294967295: offer 4294967294 passes, "
              "offer 4294967295 rejected",
              preclaim(account_sequence=UINT32_MAX,
                       offer_sequence=UINT32_MAX - 1) == "tesSUCCESS"
              and preclaim(account_sequence=UINT32_MAX,
                           offer_sequence=UINT32_MAX)
              == "temBAD_SEQUENCE"))
    add(check("preclaim_past_nonexistent_sequence_passes",
              "a past sequence with no stored offer passes preclaim; "
              "existence is not checked here",
              preclaim(account_sequence=10, offer_sequence=3)
              == "tesSUCCESS"))

    # doApply: absent offer and namespace.
    add(check("apply_absent_offer_success_no_effects",
              "no stored offer at (account, sequence): tesSUCCESS "
              "with no effects",
              do_apply(offers={}) == ("tesSUCCESS", ())))
    add(check("apply_absent_offer_repeat_success",
              "cancelling the same absent sequence twice: tesSUCCESS "
              "both times, no effects",
              do_apply(offers={}) == ("tesSUCCESS", ())
              and do_apply(offers={}) == ("tesSUCCESS", ())))
    add(check("apply_other_account_same_sequence_untouched",
              "offer stored under another account at the same "
              "sequence: tesSUCCESS, no effects, entry untouched",
              do_apply(offers=dict(other_offer)) == ("tesSUCCESS", ())
              and offer_key("bob", 5) in other_offer))
    add(check("apply_own_absent_other_sequence_untouched",
              "own offer at a different sequence is not peeked: "
              "tesSUCCESS, no effects",
              do_apply(offers={offer_key("alice", 6): True})
              == ("tesSUCCESS", ())))
    add(check("apply_no_account_tef_internal",
              "account entry absent in doApply -> tefINTERNAL",
              do_apply(account_exists=False, offers=dict(own_offer))
              == ("tefINTERNAL", ())))
    add(check("apply_no_account_precedes_offer_peek",
              "absent account masks a stored offer: tefINTERNAL, no "
              "deletion effects",
              do_apply(account_exists=False, offers=dict(own_offer))[1]
              == ()))

    # doApply present offer and the offerDelete helper.
    add(check("apply_present_offer_deleted_effects_order",
              "present offer: owner dir, book dir, owner count -1, "
              "erase, in that order; tesSUCCESS",
              do_apply(offers=dict(own_offer))
              == ("tesSUCCESS",
                  ("remove_owner_dir", "remove_book_dir",
                   "owner_count_minus_1", "erase_offer"))))
    add(check("delete_null_offer_success_no_effects",
              "offerDelete on a null entry: tesSUCCESS, no effects, "
              "owner count unchanged",
              offer_delete(offer_present=False)
              == ("tesSUCCESS", (), 3)))
    add(check("delete_owner_dir_failure_tef_bad_ledger",
              "owner directory removal fails first -> tefBAD_LEDGER, "
              "no effects recorded",
              offer_delete(owner_dir_ok=False)
              == ("tefBAD_LEDGER", (), 3)))
    add(check("delete_book_dir_failure_after_owner_removed",
              "book directory removal fails after owner directory "
              "removal -> tefBAD_LEDGER with the owner effect kept",
              offer_delete(book_dir_ok=False)
              == ("tefBAD_LEDGER", ("remove_owner_dir",), 3)))
    add(check("delete_no_additional_books_skips_loop",
              "sfAdditionalBooks absent: no additional-book effects",
              not any("additional" in e
                      for e in offer_delete(additional_books=0)[1])))
    add(check("delete_one_additional_book_removed",
              "one additional book: removed after the main book "
              "directory, before owner count",
              offer_delete(additional_books=1)[1]
              == ("remove_owner_dir", "remove_book_dir",
                  "remove_additional_book_0", "owner_count_minus_1",
                  "erase_offer")))
    add(check("delete_two_additional_books_in_order",
              "two additional books removed in array order",
              offer_delete(additional_books=2)[1]
              == ("remove_owner_dir", "remove_book_dir",
                  "remove_additional_book_0",
                  "remove_additional_book_1", "owner_count_minus_1",
                  "erase_offer")))
    add(check("delete_additional_book_first_failure",
              "first additional book removal fails -> tefBAD_LEDGER "
              "after owner and main book effects",
              offer_delete(additional_books=2, additional_fail_at=0)
              == ("tefBAD_LEDGER",
                  ("remove_owner_dir", "remove_book_dir"), 3)))
    add(check("delete_additional_book_second_failure",
              "second additional book removal fails -> tefBAD_LEDGER "
              "with the first additional effect kept",
              offer_delete(additional_books=2, additional_fail_at=1)
              == ("tefBAD_LEDGER",
                  ("remove_owner_dir", "remove_book_dir",
                   "remove_additional_book_0"), 3)))
    add(check("delete_owner_count_decremented_by_one",
              "owner count 3 -> 2 on a successful deletion, exactly "
              "-1",
              offer_delete(owner_count=3)[2] == 2
              and offer_delete(owner_count=1)[2] == 0))
    add(check("delete_owner_account_absent_count_noop_still_erases",
              "owner account entry absent at adjust time: count "
              "adjustment is a no-op, erase still happens, tesSUCCESS",
              offer_delete(owner_account_present=False)
              == ("tesSUCCESS",
                  ("remove_owner_dir", "remove_book_dir",
                   "owner_count_adjust_noop", "erase_offer"), 3)))
    add(check("delete_erase_is_last_effect",
              "erase is the final effect on every successful "
              "deletion path",
              all(offer_delete(additional_books=n)[1][-1]
                  == "erase_offer" for n in (0, 1, 3))))
    add(check("delete_failure_paths_never_erase_or_decrement",
              "every tefBAD_LEDGER path: no erase effect and owner "
              "count unchanged",
              all("erase_offer" not in r[1] and r[2] == 3
                  for r in (offer_delete(owner_dir_ok=False),
                            offer_delete(book_dir_ok=False),
                            offer_delete(additional_books=1,
                                         additional_fail_at=0)))))
    add(check("apply_present_offer_no_transfer_effect",
              "no effect transfers value, pays, or credits any "
              "account",
              not any("transfer" in e or "pay" in e or "credit" in e
                      for e in do_apply(offers=dict(own_offer))[1])))

    # Full flow ordering.
    add(check("flow_format_rejected_precedes_flags_and_preflight",
              "missing sfOfferSequence plus invalid flag: "
              "format_rejected, nothing else reached",
              apply_flow(present_fields=ALL_REQUIRED
                         - {"sfOfferSequence"}, flags=1)
              == ("format_rejected", ())))
    add(check("flow_invalid_flag_precedes_own_preflight_zero",
              "invalid flag plus offer sequence 0 -> temINVALID_FLAG, "
              "own preflight not reached",
              apply_flow(flags=1, offer_sequence=0)
              == ("temINVALID_FLAG", ())))
    add(check("flow_inner_batch_without_feature_precedes_zero",
              "tfInnerBatchTxn without featureBatch plus offer "
              "sequence 0 -> temINVALID_FLAG",
              apply_flow(flags=TF_INNER_BATCH_TXN,
                         feature_batch=False, offer_sequence=0)
              == ("temINVALID_FLAG", ())))
    add(check("flow_own_preflight_zero_precedes_preclaim",
              "offer sequence 0 plus absent account -> "
              "temBAD_SEQUENCE from preflight, preclaim not reached",
              apply_flow(offer_sequence=0, account_exists=False)
              == ("temBAD_SEQUENCE", ())))
    add(check("flow_generic_preclaim_failure_passthrough",
              "a generic preclaim failure propagates before the "
              "transactor's preclaim and doApply",
              apply_flow(generic_preclaim="terPRE_SEQ",
                         offers=dict(own_offer))
              == ("terPRE_SEQ", ())))
    add(check("flow_preclaim_future_sequence_blocks_delete",
              "future offer sequence with a stored offer at that "
              "sequence: temBAD_SEQUENCE, no deletion",
              apply_flow(offer_sequence=10, account_sequence=10,
                         offers={offer_key("alice", 10): True})
              == ("temBAD_SEQUENCE", ())))
    add(check("flow_no_account_blocks_delete",
              "absent account with a stored offer: terNO_ACCOUNT "
              "from preclaim, doApply not reached",
              apply_flow(account_exists=False, offers=dict(own_offer))
              == ("terNO_ACCOUNT", ())))
    add(check("flow_full_success_deletes_own_offer",
              "valid format, flags, sequence bound, stored own "
              "offer: tesSUCCESS with the deletion effects",
              apply_flow(offers=dict(own_offer))[0] == "tesSUCCESS"
              and apply_flow(offers=dict(own_offer))[1][-1]
              == "erase_offer"))
    add(check("flow_full_absent_offer_success_no_effects",
              "fully valid transaction naming a past absent "
              "sequence: tesSUCCESS, no effects",
              apply_flow(offers={}) == ("tesSUCCESS", ())))
    add(check("flow_other_account_offer_never_deleted",
              "fully valid transaction: another account's offer at "
              "the same sequence is never deleted",
              apply_flow(offers=dict(other_offer))
              == ("tesSUCCESS", ())))
    add(check("never_creates_offer_or_account",
              "no modelled effect creates an offer or an account",
              not any("create" in e
                      for e in do_apply(offers=dict(own_offer))[1]
                      + apply_flow(offers=dict(own_offer))[1])))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
