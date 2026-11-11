import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './design-system/tokens.css';
import './design-system/styles/index.css';
import { App } from './App';
import { SessaoProvider } from './shared/sessao';

createRoot(document.getElementById('root') as HTMLElement).render(
  <StrictMode>
    <SessaoProvider>
      <App />
    </SessaoProvider>
  </StrictMode>,
);
