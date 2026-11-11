/** Iniciais sobre fundo neutro derivado do nome. Decorativo: o nome já aparece em texto. */
const FUNDOS = ['avatar--a', 'avatar--b', 'avatar--c', 'avatar--d', 'avatar--e'];

function iniciais(nome: string): string {
  const partes = nome.trim().split(/\s+/).filter(Boolean);
  if (partes.length === 0) return '?';
  const [primeira, ultima] = [partes[0], partes[partes.length - 1]];
  return (partes.length === 1 ? primeira.slice(0, 1) : primeira[0] + ultima[0]).toLocaleUpperCase('pt-BR');
}

export function Avatar({ nome, grande }: { nome: string; grande?: boolean }) {
  const soma = [...nome].reduce((acc, c) => acc + c.charCodeAt(0), 0);
  return (
    <span className={`avatar ${FUNDOS[soma % FUNDOS.length]}${grande ? ' avatar--grande' : ''}`} aria-hidden="true">
      {iniciais(nome)}
    </span>
  );
}
