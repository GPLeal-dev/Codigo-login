# Sistema de Cadastro e Login

Aplicação desktop desenvolvida em Python para cadastrar usuários e autenticar o acesso com email e senha.

## O que o sistema faz

- Cadastra nome completo, email, telefone e senha;
- exige preenchimento de todos os campos;
- verifica se o email possui formato básico válido;
- impede o cadastro duplicado do mesmo email;
- exige senha com pelo menos 8 caracteres, letra maiúscula, número e caractere especial;
- compara a confirmação da senha;
- autentica o usuário;
- exibe uma tela de acesso liberado após o login.

## Como foi desenvolvido

A interface foi construída com `Tkinter` e os dados são armazenados localmente em um banco SQLite criado automaticamente com o nome `usuarios.db`.

As senhas não são gravadas diretamente. O sistema gera um salt aleatório e utiliza `PBKDF2-HMAC-SHA256` com 100.000 iterações para produzir o hash. A verificação é feita com comparação segura por meio de `hmac.compare_digest`.

## Tecnologias utilizadas

- Python 3
- Tkinter
- SQLite
- hashlib
- hmac
- expressões regulares

Todas as bibliotecas utilizadas fazem parte da biblioteca padrão do Python.

## Como usar

Tenha o Python 3 instalado e clone o repositório:

```bash
git clone https://github.com/GPLeal-dev/Codigo-login.git
cd Codigo-login
```

Execute:

```bash
python codigo.py
```

No Windows, se necessário:

```bash
py codigo.py
```

Na tela inicial:

1. clique em **Cadastre-se**;
2. preencha todos os dados e registre o usuário;
3. informe o email e a senha cadastrados;
4. clique em **Entrar**.

O arquivo `usuarios.db` será criado na mesma pasta do programa na primeira execução.

## Estrutura do banco

A tabela `usuarios` armazena:

- ID;
- nome completo;
- email único;
- telefone;
- salt da senha;
- hash da senha.

## Observação

Este é um projeto educacional executado localmente. Para utilização em produção ainda seriam necessários recursos adicionais, como recuperação de senha, controle de tentativas, validação completa de email e proteção dos dados pessoais.

## Autor

Desenvolvido por [Gabriel Leal](https://github.com/GPLeal-dev).
