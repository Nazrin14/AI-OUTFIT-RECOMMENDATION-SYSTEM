from icrawler.builtin import GoogleImageCrawler

# 🔥 SMALL (slim body)
crawler = GoogleImageCrawler(storage={'root_dir': 'dataset/small'})
crawler.crawl(keyword='slim person full body', max_num=30)

# 🔥 MEDIUM (average body)
crawler = GoogleImageCrawler(storage={'root_dir': 'dataset/medium'})
crawler.crawl(keyword='average body person full body', max_num=30)

# 🔥 LARGE (overweight)
crawler = GoogleImageCrawler(storage={'root_dir': 'dataset/large'})
crawler.crawl(keyword='overweight person full body', max_num=30)