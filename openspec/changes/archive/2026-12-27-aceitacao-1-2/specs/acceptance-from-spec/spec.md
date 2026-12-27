## MODIFIED Requirements

### Requirement: Afinação só por adição e dentro do teto
O skill afinado SHALL manter todos os trechos obrigatórios do skill anterior, SHALL ter versão `1.2`, SHALL continuar dentro do teto de tamanho do teste (150 linhas) e sem termo de stack ou de origem, e as cópias implantadas SHALL ser idênticas à fonte depois de `apm install`.

```gherkin
Cenário: Skill afinado cabe no teto
  Dado o skill afinado com as adições desta change
  Quando o teste de tamanho e de trechos obrigatórios roda
  Então todos os trechos antigos continuam presentes
  E o skill não passa de 150 linhas nem cita termo de stack
```

#### Scenario: Skill afinado cabe no teto
- **WHEN** o teste de tamanho e de trechos obrigatórios roda sobre o skill afinado
- **THEN** todos os trechos do skill anterior continuam presentes, a versão é `1.2` e o arquivo não passa de 150 linhas nem cita termo de stack

#### Scenario: Cópias do skill idênticas à fonte
- **WHEN** `apm install --target claude,copilot` roda depois da edição
- **THEN** as cópias em `.claude/skills/acceptance-from-spec/` e `.agents/skills/acceptance-from-spec/` são idênticas à fonte
