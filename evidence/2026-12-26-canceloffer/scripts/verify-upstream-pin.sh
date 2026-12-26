#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "CancelOffer::preflight" src/xrpld/app/tx/detail/CancelOffer.cpp
grep -n "CancelOffer::preclaim" src/xrpld/app/tx/detail/CancelOffer.cpp
grep -n "CancelOffer::doApply" src/xrpld/app/tx/detail/CancelOffer.cpp
grep -n "temBAD_SEQUENCE" src/xrpld/app/tx/detail/CancelOffer.cpp
grep -n "terNO_ACCOUNT" src/xrpld/app/tx/detail/CancelOffer.cpp
grep -n "tefINTERNAL" src/xrpld/app/tx/detail/CancelOffer.cpp
grep -n "offerDelete" src/xrpld/app/tx/detail/CancelOffer.cpp
grep -n "ttOFFER_CANCEL, 8" include/xrpl/protocol/detail/transactions.macro
grep -n "sfOfferSequence, soeREQUIRED" include/xrpl/protocol/detail/transactions.macro
grep -n "using OfferCancel = CancelOffer" src/xrpld/app/tx/detail/CancelOffer.h
grep -n "ltOFFER, 0x006f" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "sfOfferSequence,            UINT32,    25" include/xrpl/protocol/detail/sfields.macro
grep -n "offerDelete(ApplyView" src/libxrpl/ledger/View.cpp
grep -n "tefBAD_LEDGER" src/libxrpl/ledger/View.cpp
grep -n "sfAdditionalBooks" src/libxrpl/ledger/View.cpp
grep -n "adjustOwnerCount(view, view.peek" src/libxrpl/ledger/View.cpp
grep -n "indexHash(LedgerNameSpace::OFFER" src/libxrpl/protocol/Indexes.cpp
grep -n "getTxFeature" src/libxrpl/protocol/Permissions.cpp

echo "UPSTREAM PIN CHECK PASS"
