"""Mục Tra cứu. Sinh _src/ref.json (viết tay) và _src/cards.json (tự trích từ speaking-by-anti: 757 thẻ + tóm tắt 32 bài)."""
import json, re, hashlib, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SPK = Path(r"D:\English\speaking-by-anti")
HQT = "https://joyfulsteps.github.io/english-listening-rules/"

# Mỗi mục: (tiếng Anh, nghĩa, ví dụ hoặc ghi chú)
MANUAL = [
("extend", "Kéo dài câu trả lời", "Trả lời xong 1 câu mà hết ý thì chọn một cách dưới đây.", [
 ("Nói lý do", [("because ___", "vì ___", "I like autumn because it's cool."), ("The main reason is ___.", "Lý do chính là ___.", "The main reason is the price."), ("That's why ___.", "Vì vậy nên ___.", "I live alone. That's why I cook a lot.")]),
 ("Đưa ví dụ", [("For example, ___.", "Ví dụ ___.", "For example, I read on the bus."), ("like ___ and ___", "như là ___ và ___", "I cook simple things, like eggs and rice."), ("Last week, I ___.", "Tuần trước tôi ___.", "Last week, I finished a whole book.")]),
 ("So sánh trước và nay", [("I used to ___, but now I ___.", "Trước tôi ___, giờ tôi ___.", "I used to play games, but now I read."), ("When I was a child, ___.", "Hồi nhỏ ___.", "When I was a child, we had no Internet.")]),
 ("Nói mặt ngược lại", [("but ___", "nhưng ___", "It's cheap, but it's often late."), ("On the other hand, ___.", "Mặt khác, ___.", "On the other hand, it takes time."), ("Having said that, ___.", "Nói vậy chứ ___.", "Having said that, I still enjoy it.")]),
 ("Nói cảm xúc", [("It makes me feel ___.", "Nó khiến tôi thấy ___.", "It makes me feel calm."), ("I find it ___.", "Tôi thấy nó ___.", "I find it really relaxing."), ("What I like most is ___.", "Điều tôi thích nhất là ___.", "What I like most is the quiet.")]),
]),
("paraphrase", "Nói vòng khi quên từ", "Quên từ thì đừng dừng. Tả nó bằng từ dễ.", [
 ("Tả đồ vật", [("It's a kind of ___.", "Đó là một loại ___.", "It's a kind of bag for school."), ("It's something you use to ___.", "Đó là thứ dùng để ___.", "It's something you use to open bottles."), ("It looks like ___.", "Nó trông giống ___.", "It looks like a small box."), ("It's made of ___.", "Nó làm bằng ___.", "It's made of wood."), ("You can find it in ___.", "Bạn có thể thấy nó ở ___.", "You can find it in the kitchen.")]),
 ("Tả người, nơi chốn", [("It's a person who ___.", "Đó là người ___.", "It's a person who fixes cars."), ("It's a place where ___.", "Đó là nơi ___.", "It's a place where you can borrow books."), ("It's the opposite of ___.", "Nó ngược với ___.", "It's the opposite of noisy."), ("It's similar to ___, but ___.", "Nó giống ___, nhưng ___.", "It's similar to a bike, but it has an engine.")]),
 ("Câu giờ khi tìm từ", [("What's the word?", "Từ đó là gì nhỉ?", "It's, what's the word, crowded."), ("I can't remember the word, but ___.", "Tôi không nhớ từ, nhưng ___.", "I can't remember the word, but it's a kind of soup."), ("I don't know how to say it in English, but ___.", "Tôi không biết nói thế nào, nhưng ___.", "I don't know how to say it in English, but it's a feeling of missing home.")]),
 ("Đổi câu hỏi thành câu trả lời", [("popular → many people like", "phổ biến → nhiều người thích", "Many people like this sport."), ("important → matters a lot", "quan trọng → rất đáng kể", "Sleep matters a lot to me."), ("enjoy → have a good time", "thích → vui vẻ", "I always have a good time there."), ("difficult → not easy at all", "khó → chẳng dễ chút nào", "It's not easy at all."), ("expensive → cost a lot", "đắt → tốn nhiều tiền", "It costs a lot."), ("prefer → like A more than B", "thích hơn → thích A hơn B", "I like tea more than coffee."), ("nowadays → these days", "ngày nay → dạo này", "These days, everyone has a phone."), ("in my hometown → where I come from", "ở quê tôi → nơi tôi sinh ra", "Where I come from, it's very quiet.")]),
]),
("emotion", "Cụm cảm xúc", "Xếp từ nhẹ đến mạnh. Nói nhấn vào từ chỉ mức độ.", [
 ("Vui", [("I was quite pleased.", "Tôi khá hài lòng.", ""), ("I was happy about it.", "Tôi vui vì chuyện đó.", ""), ("I was really excited.", "Tôi rất háo hức.", ""), ("I was over the moon.", "Tôi sướng phát điên.", "I was over the moon when I passed."), ("It made my day.", "Nó khiến cả ngày của tôi vui.", "Her message made my day.")]),
 ("Buồn, thất vọng", [("I was a bit down.", "Tôi hơi buồn.", ""), ("I felt let down.", "Tôi thấy thất vọng.", "I felt let down by my team."), ("I was really upset.", "Tôi rất buồn.", ""), ("I was heartbroken.", "Tôi đau lòng.", "I was heartbroken when my dog died.")]),
 ("Lo, sợ", [("I was a little nervous.", "Tôi hơi hồi hộp.", ""), ("I was worried about ___.", "Tôi lo về ___.", "I was worried about the exam."), ("I was really stressed out.", "Tôi rất căng thẳng.", ""), ("I was scared to death.", "Tôi sợ muốn chết.", "")]),
 ("Giận, bực", [("It was a bit annoying.", "Hơi bực mình.", ""), ("It really bothers me.", "Nó làm tôi rất khó chịu.", "Loud music really bothers me."), ("I was so angry.", "Tôi rất giận.", ""), ("I lost my temper.", "Tôi mất bình tĩnh.", "")]),
 ("Ngạc nhiên", [("I was a bit surprised.", "Tôi hơi ngạc nhiên.", ""), ("I didn't expect that.", "Tôi không ngờ.", ""), ("I couldn't believe it.", "Tôi không tin nổi.", ""), ("I was shocked.", "Tôi sốc.", "")]),
 ("Tự hào, nhẹ nhõm", [("I was proud of myself.", "Tôi tự hào về mình.", ""), ("It was a big relief.", "Thật nhẹ cả người.", ""), ("I felt like a new person.", "Tôi thấy như thành người mới.", ""), ("It was worth it.", "Rất đáng.", "It was hard, but it was worth it.")]),
 ("Mệt, chán", [("I was a bit tired.", "Tôi hơi mệt.", ""), ("I was worn out.", "Tôi kiệt sức.", "I was worn out after the trip."), ("I got bored quickly.", "Tôi nhanh chán.", ""), ("I'm fed up with ___.", "Tôi chán ngấy ___.", "I'm fed up with the traffic.")]),
 ("Thích, không thích", [("I'm quite into ___.", "Tôi khá thích ___.", "I'm quite into old movies."), ("I'm a big fan of ___.", "Tôi rất mê ___.", "I'm a big fan of street food."), ("I'm not a big fan of ___.", "Tôi không thích ___ lắm.", "I'm not a big fan of crowds."), ("It's not my cup of tea.", "Không hợp gu tôi.", ""), ("I can't stand ___.", "Tôi không chịu nổi ___.", "I can't stand the noise.")]),
]),
("grammar", "Khung ngữ pháp khi nói", "Đọc to từng câu, giữ rõ đuôi -s và -ed.", [
 ("Nói về hiện tại", [("I usually ___.", "thói quen: động từ nguyên mẫu", "I usually walk to work."), ("She work[s] / He like[s]", "ngôi he, she, it: thêm -s", "My mother works at home."), ("I'm ___ing these days.", "việc đang làm dạo này", "I'm reading a lot these days."), ("There is / There are ___.", "có một / có nhiều", "There are two parks near here.")]),
 ("Kể chuyện đã qua", [("I ___ed.", "việc xong rồi: đuôi -ed hoặc động từ bất quy tắc", "I worked there for two years."), ("I was ___ing when ___.", "đang làm thì chuyện khác xảy ra", "I was cooking when she called."), ("I used to ___.", "trước hay làm, giờ không", "I used to live in Saigon."), ("I had already ___.", "xong trước một việc khác", "I had already left when it rained."), ("It took me ___ to ___.", "tôi mất bao lâu để làm gì", "It took me a year to learn it.")]),
 ("Nối quá khứ với bây giờ", [("I've lived here for ___.", "sống được bao lâu", "I've lived here for three years."), ("I've never ___.", "chưa từng", "I've never been abroad."), ("I've just ___.", "vừa mới", "I've just finished work.")]),
 ("Nói về tương lai", [("I'm planning to ___.", "dự định", "I'm planning to take the test."), ("I'd like to ___.", "muốn (lịch sự)", "I'd like to visit Japan."), ("I hope ___ will ___.", "hi vọng", "I hope my English will get better."), ("I might ___.", "có thể, chưa chắc", "I might change my job.")]),
 ("Câu dài hơn", [("the person who ___", "người mà ___", "She's the person who helped me."), ("the place where ___", "nơi mà ___", "It's the place where I grew up."), ("something that ___", "thứ mà ___", "It's something that I use every day."), ("___, which is ___.", "thêm nhận xét cho cả câu", "I work from home, which is great.")]),
 ("Điều kiện", [("If I have time, I ___.", "thật, hay xảy ra", "If I have time, I read."), ("If I had ___, I would ___.", "tưởng tượng", "If I had more money, I would travel."), ("If I were you, I would ___.", "khuyên", "If I were you, I would rest."), ("I wish I could ___.", "ước", "I wish I could speak faster.")]),
 ("So sánh", [("___ is ___er than ___.", "hơn (từ ngắn)", "The bus is cheaper than a taxi."), ("___ is more ___ than ___.", "hơn (từ dài)", "Reading is more relaxing than TV."), ("the most ___ I've ever ___", "nhất từng", "It's the most beautiful place I've ever seen."), ("not as ___ as ___", "không bằng", "It's not as hard as I thought.")]),
]),
("clarify", "Xin nhắc lại, gặp câu khó", "Hỏi lại không bị trừ điểm. Im lặng mới đáng lo.", [
 ("Chưa nghe rõ", [("Sorry, could you say that again?", "Xin lỗi, bạn nói lại được không?", ""), ("Sorry, I didn't catch that.", "Xin lỗi, tôi chưa nghe kịp.", ""), ("Could you repeat the question, please?", "Bạn nhắc lại câu hỏi được không?", "")]),
 ("Chưa hiểu từ", [("Sorry, what does ___ mean?", "Xin lỗi, ___ nghĩa là gì?", "Trong Part 1, giám khảo có thể chỉ nhắc lại câu hỏi."), ("Do you mean ___?", "Ý bạn là ___ phải không?", "Do you mean my job now?")]),
 ("Chủ đề lạ", [("I've never thought about that, but ___.", "Tôi chưa nghĩ về điều đó, nhưng ___.", "I've never thought about that, but I guess it's useful."), ("I don't know much about ___, but ___.", "Tôi không rành về ___, nhưng ___.", "I don't know much about art, but I like colors."), ("I haven't done that, but a friend of mine ___.", "Tôi chưa làm, nhưng một người bạn ___.", "")]),
 ("Nói sai thì sửa một lần rồi đi tiếp", [("Sorry, I mean ___.", "Xin lỗi, ý tôi là ___.", "I go, sorry, I mean I went there."), ("Or rather, ___.", "Hay đúng hơn là ___.", "It's far, or rather, it feels far."), ("Let me start again.", "Để tôi nói lại.", "")]),
]),
("intonation", "Ký hiệu ngữ điệu, ngắt cụm", "Đường cao độ của bạn nên có hình giống các ký hiệu này.", [
 ("Xuống giọng ↘", [("It's a good idea. ↘", "câu kể: xuống ở cuối", ""), ("What do you like? ↘", "câu hỏi What, Where, Why: xuống", "")]),
 ("Lên giọng ↗", [("Do you like it? ↗", "câu hỏi Yes/No: lên", ""), ("Really? ↗", "hỏi lại cho chắc: lên", ""), ("tea ↗, coffee ↗, and cake ↘", "liệt kê: lên, lên, món cuối xuống", "")]),
 ("Xuống rồi lên ↘↗", [("Well ↘↗, it depends.", "chưa chắc, còn ý sau", ""), ("It's cheap ↘↗, but it's late.", "nửa đầu treo, nửa sau xuống", "")]),
 ("Ngắt cụm |", [("When I get home | I'll call you.", "ngắt sau mệnh đề phụ", ""), ("My brother | who lives in London | is a doctor.", "phần chen giữa: nói nhỏ và thấp hơn", ""), ("To be honest | I don't like it.", "ngắt sau câu đệm", "")]),
 ("Nhấn tương phản", [("It's on WEDNESDAY, not Thursday.", "nhấn từ bị hiểu sai", ""), ("I LIKE it, but I don't LOVE it.", "nhấn hai từ đối nhau", "")]),
]),
("part23", "Khung Part 2 và Part 3", "Chỉ nhớ các bước, không học thuộc cả bài.", [
 ("Part 2: kể 1–2 phút", [("1. I'd like to talk about ___.", "Nói ngay chủ đề (10 giây)", ""), ("2. It was ___ / It's ___.", "Ai, ở đâu, khi nào (30 giây)", ""), ("3. I remember one day, ___.", "Một chuyện cụ thể (40 giây)", ""), ("4. That's why ___.", "Cảm xúc, vì sao đáng nhớ (20 giây)", "")]),
 ("Hết ý ở Part 2 thì", [("Before that, ___.", "kể chuyện trước đó", "Before that, I had never left home."), ("If I could go back, ___.", "nếu được làm lại", "If I could go back, I'd stay longer."), ("I'd recommend it to ___.", "khuyên người khác", "I'd recommend it to my friends."), ("Looking back, ___.", "nhìn lại", "Looking back, it was a good lesson.")]),
 ("Part 3: nói 30–45 giây", [("1. I think / I'd say ___.", "Ý kiến", ""), ("2. The main reason is ___.", "Lý do", ""), ("3. For example, ___.", "Ví dụ", ""), ("4. On the other hand, ___.", "Mặt khác (nếu còn ý)", "")]),
 ("Part 3: nói về mọi người, không chỉ tôi", [("Many people ___.", "Nhiều người ___.", ""), ("In my country, ___.", "Ở nước tôi ___.", ""), ("Young people tend to ___.", "Người trẻ thường ___.", ""), ("It depends on ___.", "Còn tuỳ ___.", "")]),
 ("Đoán tương lai", [("I think it will ___.", "chắc", ""), ("It will probably ___.", "khá chắc", ""), ("It might ___.", "có thể", ""), ("I doubt that ___.", "tôi không tin là ___", "")]),
]),
]

def norm(t):
    return re.sub(r"[^a-z0-9' ]", "", t.lower()).strip()

def fillers(pool):
    """80 cụm của SPK4 có audio Jon, chia 4 nhóm theo nhãn chunk:."""
    G = {"time": ("Câu giờ để nghĩ", []), "linking": ("Nối ý", []), "stuck": ("Khi bị bí", []), "collocation": ("Cụm hay đi cùng nhau", [])}
    rows = [l.rstrip("\n").split("\t") for l in open(r"D:\English\typing-app\content\speak\SPK4.tsv", encoding="utf-8")]
    head = rows[0]
    for r in rows[1:]:
        d = dict(zip(head, r)); m = re.search(r"chunk:(\w+)", d.get("tags", ""))
        if not m or m[1] not in G: continue
        x = pool.get(norm(d["text"])); a = ""
        if x:
            a = "j-" + hashlib.sha1(x["t"].encode()).hexdigest()[:10] + ".mp3"
            if not (ROOT / "audio" / a).exists(): shutil.copyfile(x["p"], ROOT / "audio" / a)
        G[m[1]][1].append([d["text"], d["meaning_vi"], "", a])
    return [list(v) for v in G.values()]

def clean(s):
    return re.sub(r"\s+", " ", s.replace("**", "").replace("`", "").replace("[AUDIT] ", "").replace("<br>", " ")).strip()

def cards():
    out = []
    for f in sorted(SPK.glob("week-0*/flashcards/W0*B*-flashcards.md")):
        txt = f.read_text(encoding="utf-8")
        b = re.search(r"W\d\dB(\d\d)", f.name)[1]
        for blk in re.split(r"\n(?=### Card )", txt)[1:]:
            fr = re.search(r"\*\*Front\*\*\s*:\s*(.*?)(?=\n\*\*(?:Answer|Back)\*\*)", blk, re.S)
            an = re.search(r"\*\*Answer\*\*\s*:\s*(.*?)(?=\n\*\*)", blk, re.S)
            bk = re.search(r"\*\*Back\*\*\s*:\s*(.*?)(?=\n\*\*Glossary\*\*|\n---|\Z)", blk, re.S)
            if not fr:  # thẻ bẫy: Bẫy → Ví dụ → Cách phòng
                fr = re.search(r"\*\*Bẫy\*\*\s*:\s*(.*?)(?=\n\*\*)", blk, re.S)
                bk = re.search(r"\*\*Ví dụ\*\*\s*:\s*(.*?)(?=\n\*\*Glossary\*\*|\n---|\Z)", blk, re.S)
            if not fr: continue
            lines = [clean(re.sub(r"^\s*[-*]\s+", "", l)) for l in (bk[1] if bk else "").split("\n")]
            out.append({"b": b, "f": clean(fr[1]), "a": clean(an[1]) if an else "", "k": [l for l in lines if l and not set(l) <= set("|-: ")]})
    return out

def lessons():
    out = []
    for f in sorted(SPK.glob("week-0*/_reference_w0*.md")):
        txt = f.read_text(encoding="utf-8")
        for m in re.finditer(r"^### Bài (\d\d): (.+?)\n(.*?)(?=^###? |\Z)", txt, re.S | re.M):
            pts = [clean(re.sub(r"^\s*[-*]\s+", "", l)) for l in m[3].split("\n") if re.match(r"\s*[-*]\s+", l)]
            out.append({"b": m[1], "t": clean(m[2]), "p": pts})
    return sorted(out, key=lambda x: x["b"])

if __name__ == "__main__":
    pool = {norm(x["t"]): x for x in json.load(open(HERE / "pool.json", encoding="utf-8"))}
    P = [{"id": "filler", "t": "Câu đệm, nối ý (có giọng Jon)", "n": "Học 3 câu mỗi ngày là đủ. Mỗi câu trả lời chỉ dùng 1–2 câu đệm.", "g": fillers(pool)}]
    for i, t, n, g in MANUAL:
        G = []
        for name, items in g:
            R = []
            for e, v, x in items:
                p = pool.get(norm(e)); a = ""
                if p:
                    a = "j-" + hashlib.sha1(p["t"].encode()).hexdigest()[:10] + ".mp3"
                    if not (ROOT / "audio" / a).exists(): shutil.copyfile(p["p"], ROOT / "audio" / a)
                R.append([e, v, x, a])
            G.append([name, R])
        P.append({"id": i, "t": t, "n": n, "g": G})
    json.dump(P, open(HERE / "ref.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    c, l = cards(), lessons()
    json.dump({"cards": c, "lessons": l}, open(HERE / "cards.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("muc", len(P), "dong", sum(len(g[1]) for p in P for g in p["g"]), "co audio", sum(1 for p in P for g in p["g"] for r in g[1] if r[3]), "| the", len(c), "| bai", len(l), [x["b"] for x in l])
