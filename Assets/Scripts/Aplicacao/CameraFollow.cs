using UnityEngine;

/// <summary>
/// Faz a câmera seguir suavemente um alvo (normalmente o Player) nos eixos
/// X e Y, sem mexer na profundidade (Z) da própria câmera — funciona com
/// qualquer configuração ortográfica sem precisar reposicionar a câmera na
/// cena.
///
/// Usa SmoothDamp em vez de Lerp puro: SmoothDamp tem uma velocidade real
/// por trás (não só "anda uma fração da distância por frame"), então a
/// câmera acelera e desacelera de forma mais natural ao alcançar o alvo,
/// em vez do "tremor"/atraso constante que Lerp costuma dar quando o alvo
/// se move a velocidade constante.
///
/// Roda em LateUpdate (depois de todo Update()) — importante pra câmera
/// reagir à posição do Player já atualizada no mesmo frame, sem ficar um
/// frame atrasada.
/// </summary>
public class CameraFollow : MonoBehaviour
{
    [Tooltip("Transform que a câmera persegue — normalmente o Player.")]
    [SerializeField] private Transform target;

    [Tooltip("Tempo aproximado (em segundos) que a câmera leva pra alcançar o alvo. Maior = câmera mais 'preguiçosa'/suave; menor = mais colada no Player.")]
    [SerializeField] private float smoothTime = 0.25f;

    [Tooltip("Velocidade máxima de deslocamento da câmera, em unidades/segundo. Evita que ela 'dispare' atrás do alvo depois de um teleporte grande (ex: reinício de fase).")]
    [SerializeField] private float maxSpeed = 40f;

    [Tooltip("Deslocamento somado à posição do alvo antes de mirar a câmera nele (ex: olhar um pouco acima da cabeça do personagem).")]
    [SerializeField] private Vector2 offset = new Vector2(0f, 0.5f);

    [Tooltip("Se desmarcado, a câmera nunca se move no eixo Y — fica travada na altura em que já estava posicionada na cena ao iniciar, só acompanhando o alvo na horizontal.")]
    [SerializeField] private bool followVertical = true;

    [Header("Limites do cenário (opcional)")]
    [Tooltip("Se marcado, a posição final da câmera é travada dentro de minPosition/maxPosition — útil pra não mostrar além da borda do cenário.")]
    [SerializeField] private bool useBounds = false;
    [SerializeField] private Vector2 minPosition;
    [SerializeField] private Vector2 maxPosition;

    [Header("Enquadramento de sala (CameraZona)")]
    [Tooltip("Tempo aproximado (em segundos) para a câmera ir até o enquadramento de uma CameraZona (posição e zoom) e para voltar dele. Maior que o smoothTime, para a abertura do zoom ficar suave.")]
    [SerializeField] private float smoothTimeZona = 0.6f;

    private Vector3 velocity;
    private float lockedY;

    // Zona de câmera (ex.: sala das alavancas da Animacao): enquanto houver
    // uma, a câmera enquadra a sala inteira em vez de seguir o alvo.
    private Camera cam;
    private float tamanhoBase;
    private float velocidadeTamanho;
    private CameraZona zona;
    private bool voltandoDaZona;

    /// <summary>Transform que a câmera persegue (a CameraZona confere se ele está dentro dela).</summary>
    public Transform Alvo => target;

    private void Awake()
    {
        // Guardado antes de qualquer movimento — é a altura que a câmera já
        // estava posicionada na cena, usada como trava quando followVertical
        // estiver desmarcado (em vez de "correr atrás" da altura do alvo).
        lockedY = transform.position.y;

        cam = GetComponent<Camera>();
        tamanhoBase = cam != null ? cam.orthographicSize : 5f;

        if (target == null)
        {
            var player = FindAnyObjectByType<AplicacaoPlayerController>();
            if (player != null)
            {
                target = player.transform;
            }
        }
    }

    private void LateUpdate()
    {
        if (target == null)
        {
            return;
        }

        if (zona != null)
        {
            // Na zona os limites do cenário não valem: quem decide o que aparece é a sala.
            Vector3 centro = new Vector3(zona.Centro.x, zona.Centro.y, transform.position.z);
            transform.position = Vector3.SmoothDamp(transform.position, centro, ref velocity, smoothTimeZona, maxSpeed);
            AjustarTamanho(zona.TamanhoPara(cam != null ? cam.aspect : 16f / 9f));
            return;
        }

        if (voltandoDaZona)
        {
            // Saindo da zona: volta para o alvo (já dentro dos limites) e para o
            // tamanho de antes no mesmo ritmo da entrada, sem tranco.
            transform.position = Vector3.SmoothDamp(transform.position, ClampToBounds(DesiredPosition()), ref velocity, smoothTimeZona, maxSpeed);
            if (AjustarTamanho(tamanhoBase))
            {
                voltandoDaZona = false;
            }
            return;
        }

        Vector3 smoothed = Vector3.SmoothDamp(transform.position, DesiredPosition(), ref velocity, smoothTime, maxSpeed);
        transform.position = ClampToBounds(smoothed);
    }

    /// <summary>Leva o tamanho ortográfico até <paramref name="alvo"/>; true quando chegou.</summary>
    private bool AjustarTamanho(float alvo)
    {
        if (cam == null || !cam.orthographic)
        {
            return true;
        }

        cam.orthographicSize = Mathf.SmoothDamp(cam.orthographicSize, alvo, ref velocidadeTamanho, smoothTimeZona);
        if (Mathf.Abs(cam.orthographicSize - alvo) < 0.005f)
        {
            cam.orthographicSize = alvo;
            velocidadeTamanho = 0f;
            return true;
        }
        return false;
    }

    /// <summary>A CameraZona avisa que o alvo entrou nela: a câmera passa a enquadrar a sala.</summary>
    public void EntrarZona(CameraZona novaZona)
    {
        zona = novaZona;
        voltandoDaZona = false;
    }

    /// <summary>A CameraZona avisa que o alvo saiu: a câmera volta a seguir o alvo e ao tamanho de antes.</summary>
    public void SairZona(CameraZona antiga)
    {
        if (zona != antiga)
        {
            return;
        }

        zona = null;
        voltandoDaZona = true;
    }

    private Vector3 DesiredPosition()
    {
        float targetY = followVertical ? target.position.y + offset.y : lockedY;
        return new Vector3(target.position.x + offset.x, targetY, transform.position.z);
    }

    private Vector3 ClampToBounds(Vector3 position)
    {
        if (useBounds)
        {
            position.x = Mathf.Clamp(position.x, minPosition.x, maxPosition.x);
            position.y = Mathf.Clamp(position.y, minPosition.y, maxPosition.y);
        }

        return position;
    }

    /// <summary>Define o alvo em runtime — útil se o Player só existir depois da câmera (ex: instanciado por outro sistema).</summary>
    public void SetTarget(Transform newTarget)
    {
        target = newTarget;
    }

    /// <summary>
    /// Para de seguir e posiciona a câmera num ponto fixo (mantém o Z) — usado
    /// na Fisica pra mostrar os puzzles, que ficam montados no centro da sala.
    /// </summary>
    public void FocarEm(Vector2 position)
    {
        enabled = false;
        velocity = Vector3.zero;
        transform.position = new Vector3(position.x, position.y, transform.position.z);
    }

    /// <summary>Volta a seguir o alvo (depois de <see cref="FocarEm"/>).</summary>
    public void Retomar()
    {
        velocity = Vector3.zero;
        enabled = true;
    }

    /// <summary>
    /// Volta a seguir o alvo já posicionada em cima dele, sem a viagem suave
    /// desde o ponto do <see cref="FocarEm"/> — usado quando o personagem vai
    /// fazer algo logo em seguida que o jogador precisa ver (ex: cair depois
    /// do puzzle de Física).
    /// </summary>
    public void RetomarNoAlvo()
    {
        Retomar();
        if (target != null)
        {
            transform.position = ClampToBounds(DesiredPosition());
        }
    }
}
