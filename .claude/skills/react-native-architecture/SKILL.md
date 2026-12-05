---
name: react-native-architecture
description: "Só para o app DreewSolution: estrutura do futuro app de loja em React Native com Expo (pastas, navegação, login, modo sem internet, EAS). Use apenas quando o Drew decidir criar o app de loja do DreewSolution."
---

# React Native Architecture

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

**Função desta skill:** estrutura de um futuro app de loja (Android e iOS) do DreewSolution em React Native com Expo: pastas, navegação, login, modo sem internet e publicação com EAS.

**Limites:** Só entra quando o Drew decidir criar o app de loja. Enquanto o app for o PWA em JavaScript puro, não sugerir trocar a tecnologia sozinha. Regras de desempenho e detalhes de tela ficam com a skill vercel-react-native-skills.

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

Production-ready patterns for React Native development with Expo, including navigation, state management, native modules, and offline-first architecture.

## When to Use This Skill

- Starting a new React Native or Expo project
- Implementing complex navigation patterns
- Integrating native modules and platform APIs
- Building offline-first mobile applications
- Optimizing React Native performance
- Setting up CI/CD for mobile releases

## Core Concepts

### 1. Project Structure

```
src/
├── app/                    # Expo Router screens
│   ├── (auth)/            # Auth group
│   ├── (tabs)/            # Tab navigation
│   └── _layout.tsx        # Root layout
├── components/
│   ├── ui/                # Reusable UI components
│   └── features/          # Feature-specific components
├── hooks/                 # Custom hooks
├── services/              # API and native services
├── stores/                # State management
├── utils/                 # Utilities
└── types/                 # TypeScript types
```

### 2. Expo vs Bare React Native

| Feature            | Expo           | Bare RN        |
| ------------------ | -------------- | -------------- |
| Setup complexity   | Low            | High           |
| Native modules     | EAS Build      | Manual linking |
| OTA updates        | Built-in       | Manual setup   |
| Build service      | EAS            | Custom CI      |
| Custom native code | Config plugins | Direct access  |

## Quick Start

```bash
# Create new Expo project
npx create-expo-app@latest my-app -t expo-template-blank-typescript

# Install essential dependencies
npx expo install expo-router expo-status-bar react-native-safe-area-context
npx expo install @react-native-async-storage/async-storage
npx expo install expo-secure-store expo-haptics
```

```typescript
// app/_layout.tsx
import { Stack } from 'expo-router'
import { ThemeProvider } from '@/providers/ThemeProvider'
import { QueryProvider } from '@/providers/QueryProvider'

export default function RootLayout() {
  return (
    <QueryProvider>
      <ThemeProvider>
        <Stack screenOptions={{ headerShown: false }}>
          <Stack.Screen name="(tabs)" />
          <Stack.Screen name="(auth)" />
          <Stack.Screen name="modal" options={{ presentation: 'modal' }} />
        </Stack>
      </ThemeProvider>
    </QueryProvider>
  )
}
```

## Detailed patterns and worked examples

Detailed pattern documentation lives in `references/details.md`. Read that file when the navigation tier above is insufficient.

## Best Practices

### Do's

- **Use Expo** - Faster development, OTA updates, managed native code
- **FlashList over FlatList** - Better performance for long lists
- **Memoize components** - Prevent unnecessary re-renders
- **Use Reanimated** - 60fps animations on native thread
- **Test on real devices** - Simulators miss real-world issues

### Don'ts

- **Don't inline styles** - Use StyleSheet.create for performance
- **Don't fetch in render** - Use useEffect or React Query
- **Don't ignore platform differences** - Test on both iOS and Android
- **Don't store secrets in code** - Use environment variables
- **Don't skip error boundaries** - Mobile crashes are unforgiving
