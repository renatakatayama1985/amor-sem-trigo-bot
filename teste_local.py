import asyncio
import sys
from main import process_message_with_gemini

# Força o terminal a usar UTF-8 para não dar erro com emojis (como o coração amarelo)
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

async def main():
    print("=" * 50)
    print(" TESTE LOCAL DO AGENTE - AMOR SEM TRIGO ")
    print(" (Simulando uma conversa no WhatsApp) ")
    print(" Digite 'sair' para encerrar a conversa. ")
    print("=" * 50)
    
    # Simulamos um número de telefone fixo para o teste manter a memória da conversa
    numero_telefone_teste = "TESTE_TERMINAL_123"
    
    while True:
        try:
            # Pega a mensagem digitada pelo usuário
            user_input = input("\nVocê: ")
            
            # Condição de saída
            if user_input.strip().lower() in ["sair", "exit", "quit"]:
                print("Encerrando o teste local. Até logo!")
                break
                
            if not user_input.strip():
                continue
                
            print("Agente: (Digitando...)")
            
            # Passa a mensagem para a IA e aguarda a resposta (usamos await pois a função é async)
            response = await process_message_with_gemini(numero_telefone_teste, user_input)
            
            # Imprime a resposta da IA
            print(f"\nAgente: {response}")
            
        except KeyboardInterrupt:
            print("\nTeste encerrado.")
            break
        except Exception as e:
            print(f"\n[Erro interno]: {e}")

if __name__ == "__main__":
    asyncio.run(main())
