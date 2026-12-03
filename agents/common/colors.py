"""에이전트별 고정 색(항상 같은 색, 굵게). 마크다운은 글자 색을 못 쓰므로 채팅·표에서는 색 네모 + 굵은 이름, PDF·HTML에서는 실제 글자 색을 쓴다."""
COLORS = {
    "buffett": ("🟥", "#C0392B", "워런 버핏"),
    "graham": ("🟦", "#1F5FBF", "벤저민 그레이엄"),
    "lynch": ("🟩", "#1E8E3E", "피터 린치"),
    "dalio": ("🟪", "#7B3FA0", "레이 달리오"),
    "soros": ("🟧", "#E67E22", "조지 소로스"),
    "kimjaewon": ("🟨", "#B8860B", "김재원"),
}


def tag(agent: str) -> str:
    """채팅·마크다운용: 색 네모 + 굵은 이름."""
    sq, _, name = COLORS[agent]
    return f"{sq} **{name}**"
