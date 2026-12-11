# Apresentação

> **Conteúdo gerado por IA (Claude).** Revise antes de usar.

Deck publicado no claude.ai: https://claude.ai/artifact/F8jSSUJkvwYhfuJ6PWvjc1 (privado até ser compartilhado pelo menu Share; exporta para PDF e PPTX).

Slides em inglês, notas do apresentador em português. **Guia em português explicando cada slide:** https://claude.ai/artifact/NZkJ6BqEJrYV7q3TwiRRja (privado até ser compartilhado). Cobre os 7 pontos do enunciado:

| Ponto | Slide |
| --- | --- |
| 1. Software alvo e problema | `target` |
| 2. Pergunta de pesquisa e motivação | `rqs` |
| 3. Técnicas | `techniques` |
| 4. Implementação e desenho experimental | `pipeline`, `design` |
| 5. Resultados principais | `rq1`, `rq2`, `rq3rq4` |
| 6. Exemplo de falha | `failure` |
| 7. Conclusões e limitações | `conclusions` |

**PDF:** `slides.pdf` (11 páginas), gerado por `node apresentacao/gerar_pdf.js` a partir de `project/`; é uma aproximação fiel do deck. O PDF oficial também pode ser exportado no próprio deck, em Share › Export.

`project/` é uma cópia dos arquivos do deck (`deck.json` + um HTML por slide). Os números vêm de `results_local/paper_stats.json`, os mesmos do artigo.

## Versão editável e roteiro de fala (mais recente)

| Arquivo | O que é |
| --- | --- |
| `slides_editavel.pptx` | **Versão atual dos slides**, com texto editável e a fala de cada slide nas notas. Gerada por `gerar_pptx.py` (uso no topo do arquivo). |
| `roteiro_apresentacao_en.md` / `.pdf` | Roteiro de fala em inglês, slide por slide (~12–14 min), com respostas para perguntas prováveis. O PDF é gerado com `ferramentas_docs/` (ver o README de lá). |
| `gerar_pptx.py` | Monta o PPTX a partir do roteiro; edite os textos dos slides aqui. |

**Diferenças em relação ao deck do claude.ai (`project/`, `slides.pdf`):** os slides 4, 5 e 6 foram refeitos para ficar mais fáceis de explicar, todos com o mesmo exemplo real, a soma 2 + 88 (grupo `0048` de `referencia/execucao_principal/records.csv`):

- **Slide 4 (técnicas):** quatro cartões, um por técnica, cada um com o exemplo; barra com a contribuição (ground truth: resposta esperada 90).
- **Slide 5 (implementação):** quatro passos definidos (skeleton, grammar, paraphrases, models) e a grade 3 × 3 com as 9 respostas reais (Qwen 100/30/200, SmolLM2 90/90/288, TinyLlama 116/106/116).
- **Slide 6 (desenho experimental):** quatro cartões em linguagem simples e glossário (ablation, b, seed).
- **Slide 7:** título "Almost two in three replies failed". **Slide 9:** usa a figura real da Ablação 1 (`paper/figures/grammar_coverage.pdf`).

O deck do claude.ai e `slides.pdf` **não** têm essas mudanças. Use o PPTX ou a versão no Google Drive.

**Google Drive:** a versão em uso é "Grammar-Based Fuzzing of Chat Models - Slides (editable, v8)" (Google Slides) e o roteiro "… - Presentation script (EN, v8).pdf". As versões v1 a v7 no Drive estão desatualizadas. O conector do Drive não edita arquivos existentes; cada mudança gerou um arquivo novo.
