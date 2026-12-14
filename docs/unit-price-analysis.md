# Generic unit price analysis — developer preview

This independent arithmetic calculator takes a set of resource rows, each with category, code, description, unit, source, coefficient (resource units per one output unit) and rate (one currency per resource unit).

Row amount = coefficient × rate. Direct unit cost is the sum of unrounded row amounts. User-entered markup is calculated on the direct cost. Only the final proposed unit price is rounded, half up to two decimal places. The API returns decimal strings, category totals and the full arithmetic trace.

POST /api/calculations/unit-price-analysis with rows and markup_pct. There are no default statutory markups or published rate tables. The result is not an approved new unit price. This implementation is not verified against any particular contract, law or technical specification. The user must validate resource units, price sources, tax treatment and applicable rounding.

This preview does not yet save analysis revisions, connect a resource library to estimates, provide an editable graphical analysis grid or implement revised-unit-price rules.

All fixtures are synthetic. Private engineering documents, workbooks, project records and extracted tables must not be committed.
