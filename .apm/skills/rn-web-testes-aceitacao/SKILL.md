---
name: rn-web-testes-aceitacao
description: Use quando o projeto é React Native Web (react-native-web com Vite) e precisa de testes de aceitação por cenário Gherkin. Cobre Jest 29 com @testing-library/react-native 14 (render, fireEvent e act assíncronos, test-renderer no lugar de react-test-renderer, React 19), conferência de versões pelos peerDependencies, arquivos de config .cjs em package type module, seam para import.meta.env, o que o RNTL não prova e a prova complementar no Chrome, e a linha Spec: por teste.
license: MIT
metadata:
  author: Emiliano Barbosa
  version: "1.0"
---

# Skill — Testes de aceitação em React Native Web

Complementa o `acceptance-from-spec` para a stack React Native Web (react-native-web servido por Vite):
cada `Cenário:` da spec vira um teste Jest com Testing Library, com a linha `Spec:` e vermelho provado
antes do código.

## 1. Versões: confira os peerDependencies antes de instalar

Não instale por memória. Antes, olhe o que cada pacote exige:

```bash
npm view @testing-library/react-native@14 peerDependencies
npm view react-native peerDependencies
```

Conjunto que funcionou, para conferir (não para copiar sem checar):

- `jest@29` (com `jest-environment-node` ou `jsdom` conforme o teste) e `babel-jest`;
- `@testing-library/react-native@14`, que usa `test-renderer` **no lugar de** `react-test-renderer`
  (instale o `test-renderer` da versão que o peer pede; `react-test-renderer` não serve com React 19);
- React 19 e a versão de `react-native` compatível com ele, também pelo peer;
- preset de Babel do React Native (`@react-native/babel-preset` ou equivalente) para o Jest.

Peer em conflito: pare e reporte; não force com `--legacy-peer-deps` sem decisão do humano.

## 2. API assíncrona da v14

Na v14, `render`, `fireEvent` e `act` são assíncronos. Sempre com `await`:

```tsx
import { render, screen, fireEvent } from '@testing-library/react-native';

// Spec: <capability> / <requisito> / <cenário>
test('<título do cenário>', async () => {
  await render(<Tela />);
  await fireEvent.press(screen.getByRole('button', { name: 'Salvar' }));
  expect(screen.getByText('Salvo')).toBeTruthy();
});
```

Esquecer o `await` gera teste que passa (ou falha) antes da renderização: falso verde. Confira o vermelho
pela **asserção** do `Então`, não por um erro de ambiente.

## 3. Arquivos de config em `.cjs`

Se o `package.json` tem `"type": "module"` (comum com Vite), o Jest e o Babel não leem `jest.config.js`
nem `babel.config.js` como CommonJS. Use `jest.config.cjs` e `babel.config.cjs`, com `module.exports`.
Arquivos de setup do Jest que usam `require` seguem a mesma regra (`.cjs`).

## 4. Seam para `import.meta.env`

`import.meta.env` não existe no Jest com Babel CommonJS. Crie um módulo `env.ts` que é o **único** lugar
a ler `import.meta.env` e exporte valores tipados; o código importa de `env.ts`. No Jest, troque o módulo
por um falso via `moduleNameMapper`:

```js
// jest.config.cjs
module.exports = {
  moduleNameMapper: {
    '^(.*)/env$': '<rootDir>/test/env.mock.ts',
  },
};
```

O `env.mock.ts` exporta valores de teste fixos (sem segredos reais). Assim nenhum teste reescreve o código
de produção para rodar.

## 5. O que o RNTL não prova

O Testing Library para React Native roda sobre uma árvore de componentes, sem DOM nem layout. Ele **não**
prova:

- **foco real** (qual elemento tem o foco do navegador, ordem de tabulação);
- **rolagem horizontal** (conteúdo que passa da largura e rola, em vez de estourar a página);
- **quebra de palavra** e de linha (texto longo que não quebra e vaza do contêiner);
- **`aria-relevant`** e afins: o react-native-web não repassa esse atributo ao DOM, então o teste de
  componente pode passar com o atributo na prop e o DOM nunca recebê-lo.

Para esses checks, o teste de componente não vale como aceitação. Declare o desvio de TDD no relatório
(ver `acceptance-from-spec`, "Provas só de navegador") ou prove também o vermelho no navegador.

## 6. Prova complementar no Chrome

Escreva um script `responsive` (por exemplo `scripts/responsive.mjs`) que abre o app servido pelo Vite
no Chrome e mede, em vários tamanhos de viewport (celular estreito, celular, tablet, desktop):

- `document.documentElement.scrollWidth <= window.innerWidth` (sem rolagem horizontal da página);
- o elemento esperado rola horizontalmente (`scrollWidth > clientWidth` com `overflow-x` adequado);
- `document.activeElement` é o esperado após a ação (foco real);
- o atributo que importa está de fato no DOM (`getAttribute`), não só na prop.

Relate por tamanho: aprovado ou reprovado e o valor medido. O script usa só o app local de desenvolvimento;
nada de credenciais reais.

## 7. A linha `Spec:` por teste

Cada teste traz a linha literal, com os três textos copiados da spec:

```
Spec: <capability> / <nome do requisito> / <título do cenário>
```

Em comentário acima do teste ou no nome do `test(...)`. Cuidado com o `spec-trace`: uma constante de rótulo
com `Spec:` literal vira cenário órfão; monte o rótulo concatenado. Na migração entre stacks com títulos
repetidos, o teste leva duas linhas `Spec:` até o `archive`. O comando do Jest (por exemplo `npx jest`)
entra no `sensors_command` (ver `install-dev-harness`, "`sensors_command` portátil").