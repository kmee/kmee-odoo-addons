Prevents duplicated products at creation time, without touching existing data:

* blocks an internal reference (`default_code`) that is exactly equal (same
  stored value) to the one of another active product of the same company (or
  without company). A difference only in upper/lower case or surrounding
  blanks is not blocked: it only shows a warning on the product form, so
  programmatic creation (e.g. NF-e import) never fails. Only records whose
  code or active flag is being created or changed are checked, so existing
  duplicates are neither rewritten (as `product_code_unique` does on install)
  nor made uneditable;
* warns, without blocking, when a product name is already in use;
* warns, without blocking, when a vendor product code is already used for
  another product of the same vendor.

Only products the current user can see (record rules, selected companies)
are taken into account, which is the same visibility the NF-e import lookup
uses; the messages never show data of products the user cannot read.
