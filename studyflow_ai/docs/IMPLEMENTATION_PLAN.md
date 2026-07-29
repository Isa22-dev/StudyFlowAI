# StudyFlow AI — Plano de Implementação por Fases

## Estado atual

O StudyFlow AI já possui uma base funcional com Flet, SQLite, serviços de IA, gamificação,
cronograma, notificações, revisão, quiz, perfil, foco, conquistas e exportação.

As próximas fases devem priorizar estabilidade, modularidade e experiência premium sem quebrar
rotas existentes.

## O que já existe

- `screens/`: telas principais do app.
- `components/`: cards, botões, animações, navegação, perfil e Study.
- `services/`: autenticação, XP, streak, estatísticas, exportação, metas, notificações, e-mail, IA, revisão, cronograma, missões e prioridade.
- `database/`: wrappers de banco e modelos.
- `theme/`: tokens de tema.
- `animations/`: exports de animações compatíveis.
- `pages/`: aliases das telas para arquitetura de pages.
- SQLite local para persistência.

## Pendências técnicas

- Reduzir `services/database.py`, que concentra schema, seeds e operações de múltiplos domínios.
- Quebrar telas grandes em componentes menores, especialmente:
  - `profile_screen.py`
  - `dashboard_screen.py`
  - `chat_screen.py`
- Criar repositórios por domínio:
  - usuário/configurações
  - tarefas/cronograma
  - avaliações/prioridades
  - revisões/flashcards
  - missões/metas
  - XP/streak
- Adicionar testes leves de compatibilidade Flet.

## Fase 0 — Auditoria e compatibilidade

Objetivo: garantir que o app continua compatível com a versão atual do Flet.

Entregas:
- Script de validação de sintaxe.
- Busca por APIs proibidas:
  - `ft.sleep`
  - `constraints=`
  - `ft.app`
  - botões com `text=`
- Imports críticos das telas e serviços.

## Fase 1 — Banco modular

Objetivo: tirar schema e seeds de `DatabaseService`.

Entregas:
- `database/schema.py`
- `database/seeds.py`
- `database/repositories/`
- `DatabaseService.initialize()` delegando para módulos menores.

## Fase 2 — Telas limpas

Objetivo: deixar cada tela como orquestradora, não como arquivo gigante.

Entregas:
- Componentes de Dashboard.
- Componentes de Perfil.
- Componentes de Chat.
- Empty/loading states reutilizáveis.

## Fase 3 — Gamificação integrada

Objetivo: consolidar XP, streak, metas e conquistas.

Entregas:
- Eventos de estudo padronizados.
- Feedback único de XP.
- Level up consistente.
- Missões e metas sincronizadas.

## Fase 4 — IA com memória

Objetivo: IA personalizada usando contexto real do aluno.

Entregas:
- `StudentContextService`.
- Prompt builder.
- OpenAI real com `.env`.
- Fallback local.

## Fase 5 — Produto premium

Objetivo: refinamento visual e experiência SaaS mobile.

Entregas:
- Calendário visual.
- Relatórios mais ricos.
- Modo professor/responsável completo.
- Notificações refinadas.
- Exportação futura Excel/PDF.

## Regras de compatibilidade

- Não usar `ft.sleep`; usar `asyncio.sleep`.
- Não usar `constraints=` em `ft.Container`.
- Não usar `ft.app`; usar `ft.run`.
- Não usar `text=` em botões quando a versão do Flet não aceitar.
- Não iniciar animações antes do controle estar montado na página.
- Telas com conteúdo longo devem ser roláveis.
- Menu inferior deve permanecer fixo fora do conteúdo rolável.
