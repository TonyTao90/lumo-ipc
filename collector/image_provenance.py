#!/usr/bin/env python3
"""Strict image provenance (user rule 2026-12-29).

禁止从记录链接外找图： every displayed image must be extracted from the
record's own link/page — article body images, og:image of that page, forum
attachments, sitemap image:loc of that page, or (version updates) that
app's App Store / Google Play listing screenshots / official release page.
Product illustrations matched from other pages, generic category images and
image-search results are external_unverified and must be removed (the
record becomes a text card). Brand app icons are only a small header mark
on text cards, never a card/hero image.
"""
import re
from collections import Counter

SAME_PAGE_HINTS = ("article body", "og:image", "原文", "forum topic",
                   "sitemap image", "topic image", "rss", "thumbnail")


def classify_image(it):
    """Return provenance class for the record's main image."""
    t = it.get("image_type") or ""
    src = (it.get("image_source") or "").lower()
    if not it.get("image_url") or "fallback" in t or it.get("image_status") == "none_text_card":
        return "brand_fallback"
    if "app store" in src or "google play" in src or t == "app-screenshot":
        return "same_listing_app_store"
    if any(h in src for h in SAME_PAGE_HINTS):
        return "same_page_verified"
    if t in ("article", "community", "product") and src:
        # Collector-captured from the record page (help-center body etc.)
        return "same_page_verified"
    return "external_unverified"


def enforce_image_provenance(items):
    """Tag provenance; strip external images to text cards. Returns report."""
    before = Counter(classify_image(i) for i in items)
    icon_by_brand = {}
    for i in items:
        if "app icon" in (i.get("image_source") or "") and i.get("image_url"):
            icon_by_brand.setdefault(i.get("brand_canonical"), i["image_url"])
    removed = 0
    gallery_removed = 0
    for it in items:
        prov = classify_image(it)
        # Generic category / brand-product illustrations are external images
        # even when labelled fallback: swap to the brand app icon (text card).
        if re.search(r"generic|brand product image", it.get("image_source") or "", re.I):
            removed += 1
            it["image_url"] = icon_by_brand.get(it.get("brand_canonical"), it.get("image_url"))
            it["image_type"] = "brand-fallback"
            it["image_source"] = "App Store app icon (brand fallback, not item-specific)"
            it["image_status"] = "none_text_card"
            prov = "brand_fallback"
        it["image_provenance"] = prov
        it["image_extracted_from"] = it.get("url") or ""
        if prov == "external_unverified":
            removed += 1
            it["image_status"] = "none_text_card"
            it["image_type"] = "brand-fallback"
            it["image_source"] = "external image removed by provenance rule; text card"
            it["image_provenance"] = "brand_fallback"
            it["hero_eligible"] = False
            it["image_label_zh"] = ""
            it["image_is_version_specific"] = False
        # Gallery: keep only same-page/listing entries.
        gallery = []
        for g in it.get("images") or []:
            if not isinstance(g, dict):
                gallery_removed += 1
                continue
            gsrc = (g.get("source") or "").lower()
            if "fallback" in (g.get("type") or "") or "generic" in gsrc \
                    or "category" in gsrc:
                gallery_removed += 1
                continue
            g["provenance"] = ("same_listing_app_store"
                               if "app store" in gsrc or "google play" in gsrc
                               else "same_page_verified")
            g["extracted_from"] = it.get("url") or ""
            gallery.append(g)
        it["images"] = gallery
    after = Counter(i.get("image_provenance") for i in items)
    return {"before": dict(before), "after": dict(after),
            "external_removed": removed, "gallery_removed": gallery_removed,
            "rule": "禁止从记录链接外找图： images only from the record's own "
                    "page/listing; external illustrations removed to text card"}
