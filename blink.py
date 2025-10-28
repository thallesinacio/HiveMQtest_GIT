import network
import time
from umqtt.simple import MQTTClient # Biblioteca de MQTT
import machine
import ubinascii
import ssl # Importar a biblioteca SSL é importante

# --- Configurações de Wi-Fi ---
# ATENÇÃO 1: Coloque seus dados do Wi-Fi
WIFI_SSID = "CHRISTIAAN NET_2.4"
WIFI_PASSWORD = "24nu4agq@@"

# --- Configurações do Broker MQTT (HiveMQ Cloud - O SEU) ---
# Copiado da sua imagem:
MQTT_BROKER = "9d03e6bac4ce41078aca74b09c28c5ff.s1.eu.hivemq.cloud"
MQTT_PORT = 8883 # Copiado da sua imagem (Porta segura TLS)
MQTT_TOPIC = "pico/dados/temperatura" # Tópico que você quer publicar

# --- SUAS CREDENCIAIS DO HIVEMQ CLOUD ---
# ATENÇÃO 2: Coloque o usuário e senha que você criou no painel do HiveMQ Cloud
# (Fica em "Access Management")
MQTT_USER = "E.R.A."
MQTT_PASSWORD = "4Kenergy"

# Gera um ID de cliente único
CLIENT_ID = b"pico_w_" + ubinascii.hexlify(machine.unique_id())

client = None

def conectar_wifi():
    """Conecta o Pico W à rede Wi-Fi."""
    print(f"Conectando ao Wi-Fi: {WIFI_SSID}...")
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)
    
    max_wait = 10
    while max_wait > 0:
        if wlan.status() < 0 or wlan.status() >= 3:
            break
        max_wait -= 1
        print('Aguardando conexão...')
        time.sleep(1)
        
    if wlan.status() != 3:
        raise RuntimeError('Falha na conexão Wi-Fi')
    else:
        print('Conectado!')
        status = wlan.ifconfig()
        print(f'IP: {status[0]}')

def conectar_mqtt():
    """Conecta ao broker MQTT seguro (TLS) com parâmetros SSL explícitos."""
    try:
        print(f"Conectando ao Broker MQTT: {MQTT_BROKER}...")
        
        # Parâmetros extras para o SSL (TLS)
        # Isso ajuda o Pico a validar o certificado do servidor (SNI)
        ssl_params = {"server_hostname": MQTT_BROKER}

        c = MQTTClient(
            CLIENT_ID, 
            MQTT_BROKER, 
            port=MQTT_PORT,
            user=MQTT_USER,
            password=MQTT_PASSWORD,
            ssl=True,
            ssl_params=ssl_params  # <-- ADICIONAMOS ISSO
        )
        
        c.connect()
        print("Conectado com sucesso ao broker!")
        return c
    except OSError as e:
        print(f"Erro ao conectar ao MQTT: {e}")
        reiniciar_pico()
        
def publicar_mensagem(client, topic, msg):
    """Publica uma mensagem no tópico especificado."""
    try:
        client.publish(topic, msg)
        print(f"Publicado no tópico '{topic}': '{msg}'")
    except OSError as e:
        print(f"Erro ao publicar: {e}")
        print("Tentando reconectar...")
        reiniciar_pico()

def reiniciar_pico():
    """Reinicia o dispositivo em caso de falha grave."""
    print("Falha crítica. Reiniciando em 5 segundos...")
    time.sleep(5)
    machine.reset()

# --- Loop Principal ---
try:
    conectar_wifi()
    client = conectar_mqtt()
    
    counter = 0
    while True:
        mensagem = f"Contagem: {counter}"
        publicar_mensagem(client, MQTT_TOPIC, mensagem)
        counter += 1
        time.sleep(5) 

except Exception as e:
    print(f"Erro inesperado: {e}")
    reiniciar_pico()