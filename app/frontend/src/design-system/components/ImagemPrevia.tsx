export function ImagemPrevia({ src, descricao }: { src: string; descricao: string }) {
  return (
    <figure className="previa">
      <img className="previa__imagem" src={src} alt={descricao} />
    </figure>
  );
}
