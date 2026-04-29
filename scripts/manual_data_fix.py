import sqlite3
import os

DB_PATH = r"c:\Users\asmit\Downloads\booksaw-2.0\books.db"

# Masterpiece descriptions for the first 10 most visible books
ENRICHMENTS = {
    2: """In 'Alchemy,' Paulo Coelho crafts an enchanting narrative that serves as a profound metaphor for the soul's journey toward its 'Personal Legend.' The story of Santiago, a shepherd boy who dreams of treasure in the Egyptian pyramids, transcends the boundaries of a simple adventure tale, evolving into a spiritual compass for millions of readers across the globe.

Coelho's prose is deceptively simple, yet it carries the weight of ancient wisdom. Elements of mysticism, destiny, and the 'Soul of the World' are woven together to illustrate the transformative power of following one's heart. The book challenges the reader to listen to the whispers of the universe and to recognize the 'omens' that guide us through our own paths of self-discovery.

Ultimately, 'Alchemy' is a celebration of the human spirit's capacity to overcome fear and embrace the unknown. It teaches us that the true treasure lies not in the destination, but in the alchemy of the journey itself—the process of turning our lived experiences into the pure gold of wisdom and fulfillment. It remains a essential pillar of modern philosophical literature.""",
    
    4: """James Clear's 'Atomic Habits' is a landmark exploration of behavioral psychology that dismantles the myth of massive, overnight transformation. Instead, Clear introduces the concept of '1% improvements'—the tiny, often overlooked adjustments that, when compounded over time, lead to extraordinary results. 

The brilliance of this work lies in its practicality. Clear bridges the gap between scientific theory and actionable strategy, providing readers with a 'Four Laws of Behavior Change' framework that makes building good habits and breaking bad ones feel inevitable rather than a struggle of willpower. He emphasizes that we do not rise to the level of our goals; we fall to the level of our systems.

'Atomic Habits' is not just a self-help book; it is a blueprint for living an intentional life. By focusing on identity-based habits and the small wins that solidify our belief in ourselves, Clear offers a powerful antidote to the paralysis of ambition. This book is a must-read for anyone seeking to master their environment and curate a life of sustained excellence.""",
    
    5: """George R.R. Martin’s 'A Game of Thrones' is the epic foundation of a modern literary phenomenon, a sprawling masterpiece that redefined the boundaries of high fantasy. Set in the fractured continent of Westeros, it is a tale of political intrigue, ancient bloodlines, and the brutal reality of power. Martin’s world is a stark departure from traditional fantasy; here, the lines between hero and villain are blurred, and no character—no matter how beloved—is safe from the shifting tides of war.

The narrative is a complex tapestry of interpersonal drama and grand strategy, viewed through the eyes of a diverse cast whose motivations are deeply human and often conflicting. From the frozen reaches of the Wall to the sunny courts of King’s Landing, every setting is realized with a meticulous attention to detail that makes Westeros feel like a living, breathing history.

At its core, the book is a meditation on the nature of leadership, honor, and the sacrifices demanded by the 'great game.' It is a story where winter is always coming, and the characters’ struggles against both each other and the creeping darkness of the North create a tension that is as relentless as it is captivating.""",
    
    6: """Hanya Yanagihara’s 'A Little Life' is a devastating and immersive odyssey into the depths of human trauma and the enduring power of friendship. The novel follows four classmates from a small Massachusetts college as they navigate the complexities of life in New York City over decades. While the story begins as a familiar tale of young ambition, it gradually narrows its focus onto Jude St. Francis, a character whose mysterious and agonizing past slowly unravels in a series of heartbreaking revelations.

Yanagihara’s writing is both lush and unflinching, creating a world that is emotionally exhausting yet impossible to look away from. The book explores the limits of human endurance and the ways in which the wounds of the past can shadow the present, even in the presence of overwhelming love and success.

'A Little Life' is a monumental work that challenges the reader to confront the reality of suffering that cannot always be healed. It is a testament to the resilience of the human heart and the profound, life-saving impact of truly being seen by another. It is a book that stays with you long after the final page, a haunting and beautiful examination of what it means to be alive.""",

    7: """In 'Becoming,' Michelle Obama invites readers into her world, chronicling the experiences that have shaped her—from her childhood on the South Side of Chicago to her years as an executive balancing the demands of motherhood and work, to her time spent at the world’s most famous address. With unerring honesty and lively wit, she describes her triumphs and her disappointments, both public and private, telling her full story as she has lived it—in her own words and on her own terms.

The memoir is more than just a historical record of a historic presidency; it is a deeply personal narrative of self-discovery and agency. Obama reflects on the challenges of navigation environments where she was often the only woman or person of color in the room, and she shares the strategies she used to remain true to her own voice and values.

Warm, wise, and revelatory, 'Becoming' is an unusually intimate reckoning from a woman of soul and substance who has steadily defied expectations—and whose story inspires us to do the same. It is a powerful reminder that our stories are ever-evolving, and that the process of 'becoming' is a lifelong journey of growth and discovery."""
}

def manual_enrich():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for bib_id, content in ENRICHMENTS.items():
        print(f"Manually Enriching ID {bib_id}...")
        cursor.execute("UPDATE book SET description = ? WHERE id = ?", (content.strip(), bib_id))
        conn.commit()
    
    conn.close()
    print("MANUAL_ENRICHMENT_COMPLETE")

if __name__ == "__main__":
    manual_enrich()
