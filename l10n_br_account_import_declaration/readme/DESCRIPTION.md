Quem importa emite a própria nota de entrada, em reais, referenciando a declaração de
importação (DI). Este módulo monta essa nota a partir da fatura do fornecedor do
exterior e da declaração, digitada ou lida do XML que o Siscomex entrega: número,
datas, desembaraço, via de transporte e adições, cada uma com o seu NCM e o imposto
que cobrou.

O Imposto de Importação é o da declaração, por adição, e compõe a base dos demais
impostos. O `vProd` de cada linha é a sua parte do valor aduaneiro da adição, e a
nota só é gerada quando fecha com os totais da declaração.
