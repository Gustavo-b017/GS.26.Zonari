export function Spinner({ rotulo }: { rotulo?: string }) {
  return (
    <span className="spinner" role={rotulo ? 'status' : undefined} aria-hidden={rotulo ? undefined : true}>
      {rotulo && <span className="sr-only">{rotulo}</span>}
    </span>
  );
}
