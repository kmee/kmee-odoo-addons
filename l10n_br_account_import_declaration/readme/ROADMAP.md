- Depende de duas mudanças no `l10n_br_fiscal` ainda em revisão na OCA: o total da
  linha de entrada de importação e o campo `ii_declared_value`.
- Adição com Imposto de Importação igual a zero volta para a alíquota do cadastro.
- Fatura em moeda estrangeira não foi validada.
- A UF de desembaraço é lida de `ufIcms` e precisa ser conferida na tela.
- `nSeqAdic` sai sempre 1.
- Importação por conta e ordem e por encomenda não informam o adquirente.
- AFRMM é digitado; a declaração não o traz.
- Só a DI é lida. A DUIMP é tratada pelo `l10n_br_duimp`.
