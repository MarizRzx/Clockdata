# Guia: Upload Manual para GitHub (Sem Terminal)

Como você não tem acesso ao CMD/PowerShell no momento, siga estes passos para subir o projeto manualmente pelo navegador ou pelo aplicativo oficial.

## Opção 1: Pelo Navegador (GitHub.com)

1. **Criar o Repositório:**
   - Acesse [github.com/new](https://github.com/new).
   - Nomeie o repositório como `pops-hours-analysis` (ou o nome de sua preferência).
   - Deixe como **Public** ou **Private**.
   - **NÃO** marque a opção "Add a README file" (já temos um pronto).
   - Clique em **Create repository**.

2. **Upload de Arquivos:**
   - Na página que abrir, procure o link **"uploading an existing file"** (fica logo abaixo do título "Quick setup").
   - Abra a pasta `c:\Users\MarianaRodrigues\Desktop\Maricota` no seu Windows Explorer.
   - Selecione **TUDO** (Ctrl+A) dentro da pasta e arraste para a área de upload no navegador.
   - Aguarde o carregamento de todos os arquivos e pastas.
   - No campo "Commit changes", digite `Initial discovery and architecture`.
   - Clique em **Commit changes**.

---

## Opção 2: GitHub Desktop (Recomendado para Windows)

Se você tiver ou puder instalar o [GitHub Desktop](https://desktop.github.com/):

1. Abra o app e vá em **File > Add local repository**.
2. Selecione a pasta `c:\Users\MarianaRodrigues\Desktop\Maricota`.
3. O app dirá que não é um repositório Git. Clique no link **"create a repository"** para transformá-lo em um.
4. Preencha o nome e clique em **Create Repository**.
5. No painel da esquerda, você verá todos os arquivos criados. No campo "Summary", digite `Setup projeto POPS`.
6. Clique em **Commit to main**.
7. Clique em **Publish repository** no topo para subir para sua conta oficial.

---

## Estrutura que você está subindo

Certifique-se de que estas pastas foram enviadas:
- `core/` (Estratégia)
- `data/` (Dados Brutos)
- `docs/` (Discovery)
- `scripts/` (Código)
- `prompts/` (Instruções para a próxima IA)
- `output/` (Resultados)
- `README.md`
- `task.md`

---

## Próximo Passo (No computador de destino)

Ao abrir este projeto em outro computador (com acesso a comandos):
1. Faça o `git clone` do seu repositório.
2. Siga as instruções no **`prompts/prompt_data_extraction.md`**.
