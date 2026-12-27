# Droidian no Motorola Moto G9 Play (guamp)

**Estado: só plano. Nada foi compilado nem testado ainda.**

Ideia: usar o kernel Android (4.19) e o vendor do próprio celular, via Halium,
em vez do kernel mainline, para aproveitar os drivers de som, câmera e tela.

## Aparelho

- XT2083-1, Snapdragon 662 (SM6115), partições A/B, bootloader desbloqueado

## Passos

1. Guardar a ROM stock do guamp, para poder voltar atrás
2. Conferir a versão do Android do vendor instalado (esperado: 11, a confirmar)
3. Achar o código do kernel 4.19 do guamp e compilar com as opções do Halium/Droidian
4. Gerar o boot.img e testar com `fastboot boot`, sem gravar
5. Instalar o rootfs do Droidian
6. Testar: tela, toque, Wi-Fi, som, câmera, bateria, carga com o celular desligado
7. Depois: Ubuntu Touch com a mesma base

## Cuidados

- Nunca publicar IMEI ou número de série (logs e prints também)
- Não colocar no repositório firmware ou arquivos proprietários da Motorola

## Relacionado

- [cheip-os-port](https://github.com/Daniel5335212/cheip-os-port): porte com kernel mainline
