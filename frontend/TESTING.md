# Тестирование фронтенда

Проект использует **Vitest** + **React Testing Library** для модульных и интеграционных тестов.

## Команды

```bash
npm test                 # все тесты
npm run test:unit        # только модульные
npm run test:integration # только интеграционные
npm run test:watch       # режим наблюдения
```

## Структура

```
src/test/
  setup.js              # jest-dom, очистка localStorage после каждого теста
  testUtils.jsx         # хелперы для AuthProvider и localStorage
  unit/                 # модульные тесты (функции, хуки, простые компоненты)
  integration/          # интеграционные (страницы, формы, контекст, API-моки)
```

## Что покрыто

| Тип | Примеры |
|-----|---------|
| Модульные | `statusClass`, `getAuthHeaders`, `useSaveFeedback`, `SaveButton`, `FormNotice`, `ProgressBar` |
| Интеграционные | `AuthContext`, `Layout`, `DashboardPage`, `AssignmentSubmissionEditor`, `AssignmentCard` |

Интеграционные тесты мокают `../api/client` через `vi.mock`, чтобы не зависеть от бэкенда.
