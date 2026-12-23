using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// Contador da bateria no HUD da Animacao ("BATERIA", uma célula por alavanca
/// e "0/2"), logo abaixo da placa VIDA. Deixa claro, desde a entrada da sala
/// das alavancas, que a porta precisa de duas: a de baixo, no poço, era
/// esquecida.
///
/// Montado em runtime pela BateriaFase (ver BateriaFase.AtualizarHud) no
/// mesmo Canvas da placa VIDA e com as mesmas peças do tema; a BateriaFase
/// esconde o contador junto com a placa (painéis e puzzles escondem a placa).
/// Cada alavanca puxada acende uma célula com um "pulo" rápido; com todas, o
/// número fica verde.
/// </summary>
public class BateriaHUD : MonoBehaviour
{
    private const float Altura = 72f;
    private const float Celula = 38f;
    private const float Passo = 50f;
    private const float InicioCelulas = 176f;
    private const float Folga = 12f;
    private const float DuracaoPulo = 0.35f;

    private Image[] celulas = new Image[0];
    private TextMeshProUGUI numero;
    private CanvasGroup grupo;
    private int maximo;
    private int mostrado = -1;
    private float puloRestante;

    /// <summary>Monta o contador logo abaixo de <paramref name="placaVida"/>, no mesmo Canvas.</summary>
    public static BateriaHUD Criar(RectTransform placaVida, int maximo)
    {
        TemaLaboratorio tema = TemaLabUI.Tema;
        Image placa = TemaLabUI.Imagem(placaVida.parent, "PlacaBateria", tema != null ? tema.painelLinha : null, TemaLabUI.Painel);
        RectTransform rt = placa.rectTransform;

        // Mesmo canto e mesma margem esquerda da placa VIDA, uma folga abaixo dela.
        // Mesma largura da placa VIDA quando cabe (com 2 alavancas, cabe).
        float largura = Mathf.Max(placaVida.rect.width, InicioCelulas + maximo * Passo + 78f);
        rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
        rt.pivot = new Vector2(0f, 1f);
        Vector3[] cantos = new Vector3[4];
        placaVida.GetWorldCorners(cantos);
        RectTransform pai = (RectTransform)placaVida.parent;
        Vector2 esquerdaBaixo = pai.InverseTransformPoint(cantos[0]);
        Vector2 topoDoPai = new Vector2(pai.rect.xMin, pai.rect.yMax);
        rt.anchoredPosition = new Vector2(esquerdaBaixo.x - topoDoPai.x, esquerdaBaixo.y - topoDoPai.y - Folga);
        rt.sizeDelta = new Vector2(largura, Altura);
        rt.SetSiblingIndex(placaVida.GetSiblingIndex() + 1);

        // A caixa do Prof, quando sobe pro topo à esquerda, passa por baixo dele também.
        placa.gameObject.AddComponent<AreaFixaNoTopo>();
        var hud = placa.gameObject.AddComponent<BateriaHUD>();
        hud.grupo = placa.gameObject.AddComponent<CanvasGroup>();
        hud.grupo.interactable = false;
        hud.grupo.blocksRaycasts = false;
        hud.maximo = Mathf.Max(1, maximo);

        TextMeshProUGUI rotulo = TemaLabUI.Rotulo(placa.transform, "Rotulo", "BATERIA", 20f);
        TemaLabUI.Posicionar(rotulo.rectTransform, new Vector2(0f, 0.5f), new Vector2(26f, 0f), new Vector2(140f, 30f));

        hud.celulas = new Image[hud.maximo];
        for (int i = 0; i < hud.maximo; i++)
        {
            RectTransform miolo = TemaLabUI.CaixaArredondada(placa.transform, "Celula" + (i + 1), TemaLabUI.Contorno, TemaLabUI.Poco, 3f);
            RectTransform caixa = (RectTransform)miolo.parent;
            TemaLabUI.Posicionar(caixa, new Vector2(0f, 0.5f), new Vector2(InicioCelulas + i * Passo, 0f), new Vector2(Celula, Celula));
            hud.celulas[i] = miolo.GetComponent<Image>();
        }

        hud.numero = TemaLabUI.Texto(placa.transform, "Numero", "", 28f, TemaLabUI.CorTexto, TemaLabUI.Fonte.MonoForte);
        hud.numero.textWrappingMode = TextWrappingModes.NoWrap;
        TemaLabUI.Posicionar(hud.numero.rectTransform, new Vector2(0f, 0.5f), new Vector2(InicioCelulas + hud.maximo * Passo + 4f, 0f), new Vector2(70f, 40f));

        hud.Definir(0, false);
        return hud;
    }

    /// <summary>Mostra <paramref name="carga"/> alavancas puxadas; <paramref name="pular"/> anima a troca.</summary>
    public void Definir(int carga, bool pular = true)
    {
        carga = Mathf.Clamp(carga, 0, maximo);
        if (carga == mostrado)
        {
            return;
        }

        if (pular && mostrado >= 0 && carga > mostrado)
        {
            puloRestante = DuracaoPulo;
        }
        mostrado = carga;

        bool cheia = carga >= maximo;
        for (int i = 0; i < celulas.Length; i++)
        {
            if (celulas[i] != null)
            {
                celulas[i].color = i < carga ? TemaLabUI.Verde : TemaLabUI.Poco;
            }
        }

        if (numero != null)
        {
            numero.text = carga + "/" + maximo;
            numero.color = cheia ? TemaLabUI.Verde : TemaLabUI.CorTexto;
        }
    }

    /// <summary>Opacidade do contador (0 = escondido).</summary>
    public float Alpha
    {
        get => grupo != null ? grupo.alpha : 1f;
        set { if (grupo != null) grupo.alpha = value; }
    }

    private void Update()
    {
        if (puloRestante <= 0f)
        {
            return;
        }

        puloRestante = Mathf.Max(0f, puloRestante - Time.unscaledDeltaTime);
        float t = 1f - puloRestante / DuracaoPulo;
        float escala = 1f + 0.12f * Mathf.Sin(t * Mathf.PI);
        transform.localScale = new Vector3(escala, escala, 1f);
    }
}
