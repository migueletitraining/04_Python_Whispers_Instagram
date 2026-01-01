import openai
from dotenv import load_dotenv
import os
from PIL import Image
import shutil
from instabot import Bot
import requests

def openai_whisper_transcrever(caminho_audio, nome_arquivo, modelo_whisper, openai):
    print("Estou transcrevendo com o whispers ...")

    audio = open(caminho_audio, "rb")

    resposta = openai.Audio.transcribe(
        api_key=openai.api_key,
        model = modelo_whisper,
        file = audio
    )

    transcricao = resposta.text

    with open(f"texto_completo_{nome_arquivo}.txt", "w",encoding='utf-8') as arquivo_texto:
        arquivo_texto.write(transcricao)

    return transcricao

def openai_gpt_criar_hashtag(resumo_instagram, nome_arquivo, openai):
    print("Gerando as hashtags com a open ai ... ")

    prompt_sistema = """
    Assuma que você é um digital influencer digital e que está construindo conteúdos das áreas de tecnologia em uma plataforma de áudio (podcast).

    Os textos produzidos devem levar em consideração uma persona que consumirá os conteúdos gerados. Leve em consideração:

    - Seus seguidores são pessoas super conectadas da área de tecnologia, que amam consumir conteúdos relacionados aos principais temas da área de computação;
    - Você deve utilizar o gênero neutro na construção do seu texto;
    - Os textos serão utilizados para convidar pessoas do instagram para consumirem seu conteúdo de áudio;
    - O texto deve ser escrito em português do Brasil;
    - A saída deve conter 5 hashtags.

    """

    prompt_usuario =f'Aqui está um resumo de um texto "{resumo_instagram}". Por favor, gere 5 hashtags que sejam relevantes para este texto e que possam ser publicadas no Instagram.  Por favor, faça isso em português do Brasil '

    resposta = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {
                "role": "system",
                "content" : prompt_sistema
            },
            {
                "role": "user",
                "content": prompt_usuario
            }
        ],
        temperature = 0.6
    )

    hashtags = resposta["choices"][0]["message"]["content"]

    with open(f"hashtag_{nome_arquivo}.txt", "w",encoding='utf-8') as arquivo_texto:
        arquivo_texto.write(hashtags)
    
    return hashtags

def openai_dalle_gerar_imagem(resolucao, resumo_para_imagem, nome_arquivo, openai, qtd_imagens = 1):
    print("Criando uma imagem utilizando a API do DALL-E ...")

    prompt_user = f"Uma pintura ultra futurista, textless, 3d que retrate: {resumo_para_imagem}"
    
    resposta = openai.Image.create(
        prompt =prompt_user,
        n = qtd_imagens,
        size = resolucao
    )

    print(resposta["data"][0].url)

    return resposta["data"]

def postar_instagram(caminho_imagem, texto, user, password):
    if os.path.exists("config"):
        shutil.rmtree("config")
    bot = Bot()
    bot.login(username=user, password=password)
    resposta = bot.upload_photo(caminho_imagem, caption=texto)

def ferramenta_download_imagem(nome_arquivo,imagem_gerada, qtd_imagens):
    lista_nome_imagens = []
    try:
        for contador_imagens in range(0,qtd_imagens):
            caminho = imagem_gerada[contador_imagens].url
            imagem = requests.get(caminho)
            with open(f"{nome_arquivo}_{contador_imagens}.png", "wb") as arquivo_imagem:
                arquivo_imagem.write(imagem.content)
            lista_nome_imagens.append(f"{nome_arquivo}_{contador_imagens}.png")
        return lista_nome_imagens
    except:
        print("Ocorreu um erro")
        return None

def ferramenta_converter_png_para_jpg(caminho_imagem_escolhida, nome_arquivo):
    img_png = Image.open(caminho_imagem_escolhida)
    img_png.save(caminho_imagem_escolhida.split(".")[0]+".jpg")
    return caminho_imagem_escolhida.split(".")[0] + ".jpg"

def selecionar_imagem(lista_nome_imagens):
    opcao = int(input("Qual imagem você deseja selecionar, informe o número do sufixo da imagem gerada? "))
    if opcao < 0 or opcao > 3:
        opcao = 0
    return lista_nome_imagens[opcao]

def ferramenta_ler_arquivo(nome_arquivo):
    try:
        with open(nome_arquivo, "rb") as arquivo:
            return arquivo.read()
    except IOError as e:
        print(f"Erro no carregamento de arquivo: {e}")

def ferramenta_converte_string(dado):
    if isinstance(dado, bytes):
        return str(dado.decode())
    return dado

def confirmar_postagem(caminho_imagem_convertida, legenda_postagem):
    print(f"\nCaminho Imagem: {caminho_imagem_convertida}")
    print(f"\Legenda: {legenda_postagem}")
    print("\n\nDeseja postar os dados acima no seu instagram? Digite 's' para sim e 'n' para não.")
    return input()

def main():
    load_dotenv()

    caminho_audio = "podcasts/hipsters_154_testes_short.mp3"
    nome_arquivo = "hipsters_154_testes_short"
    url_podcast = "url_podscast"
    
    api_openai = os.getenv("API_KEY_OPENAI")
    openai.api_key = api_openai
    qtd_imagens = 4
    resolucao = "1024x1024"
    modelo_whisper = "whisper-1"

    usuario_instagram = os.getenv("USER_INSTAGRAM")
    senha_instagram = os.getenv("PASSWORD_INSTAGRAM")

    transcricao_completa = ferramenta_ler_arquivo("texto_completo_hipsters_154_testes_short.txt")
    resumo_instagram = ferramenta_ler_arquivo("resumo_instagram_hipsters_154_testes_short.txt")
    hashtags = ferramenta_ler_arquivo("hashtag_hipsters_154_testes_short.txt")

    resumo_imagem_instagram = ferramenta_ler_arquivo("texto_para_geracao_imagem_hipsters_154_testes_short.txt")

    imagem_gerada = openai_dalle_gerar_imagem(resolucao, resumo_imagem_instagram, nome_arquivo, openai, qtd_imagens )
    lista_nome_imagens = ferramenta_download_imagem(nome_arquivo,imagem_gerada, qtd_imagens)
    
    caminho_imagem_escolhida = selecionar_imagem(lista_nome_imagens)
    caminho_imagem_convertida = ferramenta_converter_png_para_jpg(caminho_imagem_escolhida, nome_arquivo)


    if confirmar_postagem(caminho_imagem_convertida, "Link do Podcast: " + url_podcast + " \n" + ferramenta_converte_string(resumo_instagram) + "\n" + ferramenta_converte_string(hashtags)).lower() == "s":
            postar_instagram(caminho_imagem_convertida, 
                        "Link do Podcast: " + url_podcast + " \n" + ferramenta_converte_string(resumo_instagram) + "\n" + ferramenta_converte_string(hashtags), 
                        usuario_instagram, 
                        senha_instagram)

if __name__ == "__main__":
    main()