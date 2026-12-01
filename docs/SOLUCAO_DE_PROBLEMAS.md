# Solução de problemas

| Sintoma | Causa | Solução |
|---|---|---|
| `TypeError: open() got an unexpected keyword argument 'metadata_errors'` | Pacote `av >= 18` incompatível com `faster-whisper 1.2.x` | `python -m pip install "av>=11,<18"` |
| `[lla] cuda/float16 indisponível` e continua rodando | Sem GPU NVIDIA, CUDA ausente ou sem VRAM | O recuo para CPU (`int8`) é automático. Para ir direto à CPU: `--dispositivo cpu` |
| `CUDA out of memory` em `large-v3` | GPU de 4 GB | Defina `WHISPER_COMPUTE_TYPE=int8_float16` ou use `--modelo medium` |
| Demora na 1ª execução | Download do modelo no Hugging Face (`small` ~0,5 GB, `medium` ~1,5 GB) | Ocorre apenas uma vez por máquina (cache em `~/.cache/huggingface`) |
| `sem_chave_gemini` | Falta `GOOGLE_API_KEY` | Configure no `.env` (veja [CONFIGURACAO.md](CONFIGURACAO.md)) ou rode sem `--revisar` |
| `lotes_falhos > 0` na revisão | O Gemini retornou contagem diferente de blocos após retentativas | Os lotes afetados mantêm o texto original sem corromper tempos; reduza `REVIEWER_BATCH_SIZE` para `15` |
| Termo técnico transcrito errado | Fora do glossário | Passe `--vocabulario meu_nicho.txt` com os nomes corretos e use `--refazer` |
| Acentos quebrados no `cmd.exe` antigo | Code page diferente de UTF-8 | Use UTF-8 no terminal (`chcp 65001`) |
