# Space Dodger 🚀
Jogo 2D feito com **PyGame** 

## 🎮 Como jogar
- Mova a nave com as setas **← →**.
- Desvie dos **asteroides e alienígenas**.
- Colete os **brilhinhos** (pontos).
- Sobreviva o máximo possível — a pontuação aumenta com o tempo e brilhos coletados.

## 🧩 Funcionalidades
- 2 fases progressivas.
- Dificuldade: Normal ou Difícil.
- Ranking com pontuação salva em **SQLite**.
- Menu principal com Iniciar, Dificuldade, Ranking e Sair.
- Log de erros em `error.log`.

## ▶️ Executar
```bash
pip install -r requirements.txt
python main.py
```

## 🧱 Estrutura
```
space_game/
├── main.py
├── game.py
├── menu.py
├── db.py
├── settings.py
├── logger_setup.py
├── README.md
├── requirements.txt
```

## 📚 Dependências
- Python 3.10+
- pygame
- sqlite3 (nativo do Python)
