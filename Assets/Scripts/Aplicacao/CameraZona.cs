using UnityEngine;

/// <summary>
/// Área da fase em que a câmera para de seguir o jogador e mostra uma sala
/// inteira, abrindo o zoom se precisar. Feita para a sala das alavancas da
/// Animacao: seguindo o robô, a câmera cortava o fundo do poço e a alavanca
/// de baixo ficava fora da tela.
///
/// Enquanto o alvo do CameraFollow estiver dentro de <see cref="gatilho"/>, a
/// câmera vai suavemente para o centro de <see cref="enquadrar"/>, com o
/// tamanho ortográfico que faz essa área caber inteira na tela (na proporção
/// de tela atual, então também funciona em 4:3 e 16:10). Quando o alvo sai,
/// a câmera volta a segui-lo e ao tamanho de antes.
///
/// Não usa collider: confere a posição do alvo a cada frame, então também
/// funciona depois de reiniciar a fase ou de o jogador ser reposicionado.
/// As duas áreas aparecem na Scene (amarelo = gatilho, ciano = enquadramento).
/// </summary>
public class CameraZona : MonoBehaviour
{
    [Tooltip("Área do mundo (x, y = canto de baixo à esquerda) em que o jogador ativa a zona.")]
    [SerializeField] private Rect gatilho = new Rect(38.4f, -7f, 23f, 10.66f);

    [Tooltip("Área do mundo que a câmera mostra inteira enquanto o jogador está na zona.")]
    [SerializeField] private Rect enquadrar = new Rect(38.2f, -7f, 23.2f, 10.66f);

    [Tooltip("Tamanho ortográfico mínimo dentro da zona (a câmera nunca fica mais perto que isso).")]
    [SerializeField] private float tamanhoMinimo = 5f;

    /// <summary>O jogador está dentro da zona agora.</summary>
    public bool JogadorDentro { get; private set; }

    /// <summary>O jogador já entrou na zona alguma vez nesta fase.</summary>
    public bool JaEntrou { get; private set; }

    /// <summary>Centro da área enquadrada, em coordenadas do mundo.</summary>
    public Vector2 Centro => enquadrar.center;

    private CameraFollow cameraFollow;

    /// <summary>Tamanho ortográfico que faz a área <see cref="enquadrar"/> caber inteira na tela.</summary>
    public float TamanhoPara(float aspecto)
    {
        float porAltura = enquadrar.height * 0.5f;
        float porLargura = enquadrar.width * 0.5f / Mathf.Max(0.1f, aspecto);
        return Mathf.Max(tamanhoMinimo, porAltura, porLargura);
    }

    private void Start()
    {
        cameraFollow = FindAnyObjectByType<CameraFollow>();
    }

    private void Update()
    {
        if (cameraFollow == null || cameraFollow.Alvo == null)
        {
            return;
        }

        bool dentro = gatilho.Contains((Vector2)cameraFollow.Alvo.position);
        if (dentro == JogadorDentro)
        {
            return;
        }

        JogadorDentro = dentro;
        if (dentro)
        {
            JaEntrou = true;
            cameraFollow.EntrarZona(this);
        }
        else
        {
            cameraFollow.SairZona(this);
        }
    }

    private void OnDisable()
    {
        if (JogadorDentro && cameraFollow != null)
        {
            cameraFollow.SairZona(this);
        }
        JogadorDentro = false;
    }

    private void OnDrawGizmos()
    {
        Gizmos.color = new Color(1f, 0.8f, 0.2f, 0.9f);
        Gizmos.DrawWireCube(gatilho.center, gatilho.size);
        Gizmos.color = new Color(0.37f, 0.83f, 0.91f, 0.9f);
        Gizmos.DrawWireCube(enquadrar.center, enquadrar.size);
    }
}
