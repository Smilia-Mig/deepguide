import bleach
import re
import spacy

# Carrega o motor de Inteligência Artificial para Português
nlp = spacy.load("pt_core_news_sm")

def higienizar_texto(texto_bruto: str) -> str:
    """
    Remove tags HTML/Scripts (Anti-XSS) e anonimiza dados sensíveis (LGPD).
    """
    # 1. Proteção Anti-Injeção: Remove qualquer tentativa de código HTML ou Script
    texto_limpo = bleach.clean(texto_bruto, tags=[], strip=True)
    
    # 2. Regex: Remove padrões exatos de Telefone e CPF
    texto_limpo = re.sub(r'\d{3}\.\d{3}\.\d{3}-\d{2}', '[CPF_ANONIMIZADO]', texto_limpo)
    texto_limpo = re.sub(r'\(\d{2}\)\s\d{4,5}-\d{4}', '[TELEFONE_ANONIMIZADO]', texto_limpo)
    
    # 3. Reconhecimento de Entidades Nomeadas (NER) com spaCy
    doc = nlp(texto_limpo)
    tokens = []
    for token in doc:
        # Se o spaCy identificar que o token faz parte do nome de uma pessoa (PER)
        if token.ent_type_ == "PER":
            tokens.append("[NOME_ANONIMIZADO]")
        else:
            tokens.append(token.text)
            
    # Ajusta os espaços do texto final
    resultado = " ".join(tokens)
    return resultado.replace(" [NOME_ANONIMIZADO] ", " [NOME_ANONIMIZADO] ")