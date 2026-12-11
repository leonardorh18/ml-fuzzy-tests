# Ferramentas para os documentos

> **Conteúdo gerado por IA (Claude).** Revise antes de usar.

Converte os roteiros em Markdown para PDF (A4), com o mesmo estilo usado nos PDFs versionados.

Requer `pandoc` e Node com Playwright (Chromium).

```bash
pandoc apresentacao/roteiro_apresentacao_en.md -s --embed-resources -c ferramentas_docs/md.css \
    --metadata pagetitle="Project presentation script" -o /tmp/roteiro.html
node ferramentas_docs/md_para_pdf.js /tmp/roteiro.html apresentacao/roteiro_apresentacao_en.pdf
```

Use `--metadata pagetitle=` (e não `title`): com `title`, o pandoc gerou caracteres corrompidos no cabeçalho.
O caminho do HTML passado ao script deve ser absoluto.
