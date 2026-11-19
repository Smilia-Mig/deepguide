import sys
import os

# Adiciona a pasta 'backend' ao caminho do Python para conseguir importar os serviços
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from services.qdrant import salvar_no_qdrant, buscar_no_qdrant


def testar_isolamento():
    print("\n--- INICIANDO TESTE DE ISOLAMENTO MULTI-TENANT ---")
    
    # 1. Ingestão VeloTech
    salvar_no_qdrant(
        tenant_id="velotech", 
        texto="Manual confidencial do assistente robótico VeloTech.", 
        nome_arquivo="velotech_doc.txt"
    )
    
    # 2. Ingestão Empresa B
    salvar_no_qdrant(
        tenant_id="empresa_b", 
        texto="Relatório financeiro e faturamento interno da Empresa B.", 
        nome_arquivo="empresa_b_doc.txt"
    )
    
    # 3. Consulta feita pelo tenant VeloTech
    resultados_velotech = buscar_no_qdrant(tenant_id="velotech", query="assistente robótico")
    print("\nResultados retornados para VeloTech:")
    for r in resultados_velotech:
        print(f" - {r['texto']} (Arquivo: {r['arquivo']})")
    
    # 4. Validação de segurança
    textos = [r["texto"] for r in resultados_velotech]
    assert not any("Empresa B" in t for t in textos), "FALHA DE SEGURANÇA: Dados da Empresa B vazaram para VeloTech!"
    
    print("\n✅ SUCESSO: Nenhum dado do Tenant B vazou para o Tenant A!\n")


if __name__ == "__main__":
    testar_isolamento()