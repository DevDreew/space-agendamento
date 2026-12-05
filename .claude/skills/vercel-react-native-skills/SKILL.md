---
name: vercel-react-native-skills
description: "Só para o app DreewSolution: boas práticas de desempenho do futuro app React Native (listas, animações, imagens, área segura). Use apenas quando já existir código React Native do DreewSolution."
license: MIT
metadata:
  author: vercel
  version: '1.0.0'
---

# React Native Skills

## Regras do DreewSolution (valem antes de tudo neste arquivo)

Esta skill trabalha só no app DreewSolution. Em qualquer outro projeto, ela não é usada.

**O projeto**
- SaaS de agendamento para barbearias. Hoje é um app web instalável (PWA) em JavaScript puro: `src/app.js`, `src/app.css` e `deploy/buscar.html` (página inicial com o mapa).
- Banco e funções: Supabase, projeto `yxfhlmgxgyystthnfhfd`. Site: https://dreewsolution.vercel.app (Vercel). Código: repositório DevDreew/space-agendamento.
- Antes de mudar qualquer coisa: ler o código e o banco atuais, manter o que já funciona, não recriar do zero e testar antes de dizer que está pronto.

**Dados e acesso**
- Nunca alterar os dados da barbearia Space nem bancos ativos sem o Drew pedir com essas palavras.
- Nunca apagar dados existentes.
- Só endrewfaisca0@gmail.com é dono e admin da plataforma.
- Cada barbearia só enxerga os próprios dados. O cliente tem uma conta única (WhatsApp e senha) ligada às barbearias dele.
- Nunca publicar segredos (por exemplo a robo_chave).

**Marca e telas**
- Cores: preto e dourado, com a coruja amarela (Dree). Sem azul.
- Textos do app profissionais e sem emoji. Mensagens de WhatsApp podem ter emoji.
- Nada de dado inventado como se fosse real e nada de botão sem função.

**Regras de produto**
- O mapa aparece só na página inicial. Quem entra pelo link de uma barbearia não vê outras barbearias.
- O cliente nunca envia WhatsApp. Quem envia é o número próprio do app ou o barbeiro, com um toque.
- O WhatsApp pessoal do Drew (11940039508) não envia nem recebe mensagens de barbearias.
- Nada de Meta e nada de n8n, a não ser que o Drew peça.
- Ao responder, dar links completos e clicáveis.

## Esta skill na equipe do DreewSolution

**Função desta skill:** desempenho e detalhes de tela do futuro app React Native do DreewSolution: listas, animações, imagens, área segura e componentes.

**Limites:** Só entra quando já existir código React Native do DreewSolution. Não decide a estrutura do app (isso é da react-native-architecture) nem mexe no PWA atual.

**Não entra sozinha.** Só é usada quando o pedido é sobre o DreewSolution e cabe na função acima. Se o pedido for de outra função, deixar para a skill certa:

| Função | Skill |
| --- | --- |
| Banco, segurança, isolamento entre barbearias | saas-multi-tenant |
| Testar no navegador | agent-browser |
| Desenhar telas no Penpot | penpot-uiux-design |
| Prompt de design para Lovable, Cursor ou Bolt | design-prompt-generator-v2 |
| Estrutura do futuro app de loja (React Native) | react-native-architecture |
| Desempenho e detalhes do app React Native | vercel-react-native-skills |

Se o que esta skill recomenda bater de frente com as regras acima, valem as regras do DreewSolution.

Comprehensive best practices for React Native and Expo applications. Contains
rules across multiple categories covering performance, animations, UI patterns,
and platform-specific optimizations.

## When to Apply

Reference these guidelines when:

- Building React Native or Expo apps
- Optimizing list and scroll performance
- Implementing animations with Reanimated
- Working with images and media
- Configuring native modules or fonts
- Structuring monorepo projects with native dependencies

## Rule Categories by Priority

| Priority | Category         | Impact   | Prefix               |
| -------- | ---------------- | -------- | -------------------- |
| 1        | List Performance | CRITICAL | `list-performance-`  |
| 2        | Animation        | HIGH     | `animation-`         |
| 3        | Navigation       | HIGH     | `navigation-`        |
| 4        | UI Patterns      | HIGH     | `ui-`                |
| 5        | State Management | MEDIUM   | `react-state-`       |
| 6        | Rendering        | MEDIUM   | `rendering-`         |
| 7        | Monorepo         | MEDIUM   | `monorepo-`          |
| 8        | Configuration    | LOW      | `fonts-`, `imports-` |

## Quick Reference

### 1. List Performance (CRITICAL)

- `list-performance-virtualize` - Use FlashList for large lists
- `list-performance-item-memo` - Memoize list item components
- `list-performance-callbacks` - Stabilize callback references
- `list-performance-inline-objects` - Avoid inline style objects
- `list-performance-function-references` - Extract functions outside render
- `list-performance-images` - Optimize images in lists
- `list-performance-item-expensive` - Move expensive work outside items
- `list-performance-item-types` - Use item types for heterogeneous lists

### 2. Animation (HIGH)

- `animation-gpu-properties` - Animate only transform and opacity
- `animation-derived-value` - Use useDerivedValue for computed animations
- `animation-gesture-detector-press` - Use Gesture.Tap instead of Pressable

### 3. Navigation (HIGH)

- `navigation-native-navigators` - Use native stack and native tabs over JS navigators

### 4. UI Patterns (HIGH)

- `ui-expo-image` - Use expo-image for all images
- `ui-image-gallery` - Use Galeria for image lightboxes
- `ui-pressable` - Use Pressable over TouchableOpacity
- `ui-safe-area-scroll` - Handle safe areas in ScrollViews
- `ui-scrollview-content-inset` - Use contentInset for headers
- `ui-menus` - Use native context menus
- `ui-native-modals` - Use native modals when possible
- `ui-measure-views` - Use onLayout, not measure()
- `ui-styling` - Use StyleSheet.create or Nativewind

### 5. State Management (MEDIUM)

- `react-state-minimize` - Minimize state subscriptions
- `react-state-dispatcher` - Use dispatcher pattern for callbacks
- `react-state-fallback` - Show fallback on first render
- `react-compiler-destructure-functions` - Destructure for React Compiler
- `react-compiler-reanimated-shared-values` - Handle shared values with compiler

### 6. Rendering (MEDIUM)

- `rendering-text-in-text-component` - Wrap text in Text components
- `rendering-no-falsy-and` - Avoid falsy && for conditional rendering

### 7. Monorepo (MEDIUM)

- `monorepo-native-deps-in-app` - Keep native dependencies in app package
- `monorepo-single-dependency-versions` - Use single versions across packages

### 8. Configuration (LOW)

- `fonts-config-plugin` - Use config plugins for custom fonts
- `imports-design-system-folder` - Organize design system imports
- `js-hoist-intl` - Hoist Intl object creation

## How to Use

Read individual rule files for detailed explanations and code examples:

```
rules/list-performance-virtualize.md
rules/animation-gpu-properties.md
```

Each rule file contains:

- Brief explanation of why it matters
- Incorrect code example with explanation
- Correct code example with explanation
- Additional context and references

## Full Compiled Document

For the complete guide with all rules expanded: `AGENTS.md`
