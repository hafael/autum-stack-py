/**
 * ImageService
 * Utilitário para processamento de imagens no cliente (Frontend)
 */

export const processImage = async (input: File | string, size: number = 500): Promise<File> => {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = "Anonymous"; // Permite carregar URLs externas para o Canvas (se permitido pelo servidor)

    img.onload = () => {
      const canvas = document.createElement("canvas");
      const ctx = canvas.getContext("2d");

      if (!ctx) {
        reject(new Error("Não foi possível obter o contexto do Canvas"));
        return;
      }

      // Definir dimensões finais (Quadrado)
      canvas.width = size;
      canvas.height = size;

      // Cálculo de Crop Centralizado (cover)
      let sourceX = 0;
      let sourceY = 0;
      let sourceWidth = img.width;
      let sourceHeight = img.height;

      if (img.width > img.height) {
        sourceWidth = img.height;
        sourceX = (img.width - img.height) / 2;
      } else {
        sourceHeight = img.width;
        sourceY = (img.height - img.width) / 2;
      }

      // Desenhar no Canvas com Redimensionamento e Crop
      ctx.drawImage(
        img,
        sourceX,
        sourceY,
        sourceWidth,
        sourceHeight,
        0,
        0,
        size,
        size
      );

      // Converter para Blob (PNG)
      canvas.toBlob((blob) => {
        if (!blob) {
          reject(new Error("Erro ao converter imagem para Blob"));
          return;
        }

        // Criar um novo objeto File a partir do Blob
        const processedFile = new File([blob], "processed_image.png", {
          type: "image/png",
          lastModified: Date.now(),
        });

        // Verificação final de tamanho (2MB)
        if (processedFile.size > 2 * 1024 * 1024) {
          reject(new Error("A imagem processada ainda excede o limite de 2MB. Tente uma imagem menos complexa."));
        } else {
          resolve(processedFile);
        }
      }, "image/png");
    };

    img.onerror = () => reject(new Error("Erro ao carregar imagem"));

    // Definir a fonte da imagem
    if (typeof input === "string") {
      img.src = input;
    } else {
      const reader = new FileReader();
      reader.onload = (e) => (img.src = e.target?.result as string);
      reader.onerror = () => reject(new Error("Erro ao ler arquivo local"));
      reader.readAsDataURL(input);
    }
  });
};
