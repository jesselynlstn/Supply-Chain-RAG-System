import json
import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import os

# Path to the cleaned components data
COMPONENTS_FILE = "data/processed/components_cleaned.json"
OUTPUT_FILE = "data/raw/company_info.csv"

def extract_companies():
    """Extract unique manufacturers and sellers from the cleaned components data"""
    with open(COMPONENTS_FILE, 'r') as f:
        components = json.load(f)
    
    manufacturers = set()
    sellers = set()
    
    for component in components:
        # Extract manufacturer
        if component.get('manufacturer'):
            manufacturers.add(component['manufacturer'])
        
        # Extract sellers
        if component.get('sellers'):
            for seller in component['sellers']:
                if seller.get('company'):
                    sellers.add(seller['company'])
    
    return {
        'manufacturers': sorted(list(manufacturers)),
        'sellers': sorted(list(sellers))
    }

def search_wikipedia(company_name):
    """Search for the company on Wikipedia with electronics/semiconductor context"""
    # Be nice to Wikipedia with a small delay
    time.sleep(1)
    
    # Try various search terms with industry context
    search_attempts = [
        f"{company_name} semiconductor",
        f"{company_name} electronics",
        f"{company_name} technology",
        f"{company_name} components",
        company_name  # Plain company name as fallback
    ]
    
    for search_term in search_attempts:
        # Try search first instead of direct URL
        search_url = f"https://en.wikipedia.org/w/index.php?search={search_term.replace(' ', '+')}"
        
        try:
            response = requests.get(search_url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Check if we're on a search results page
                if soup.select_one('.searchresults'):
                    # Look for results that contain keywords related to electronics/semiconductors
                    search_results = soup.select('.mw-search-result-heading a')
                    
                    for result in search_results[:3]:  # Check top 3 results
                        # Get the snippet of text that appears with the search result
                        result_item = result.find_parent('li')
                        snippet = result_item.select_one('.searchresult') if result_item else None
                        snippet_text = snippet.text.lower() if snippet else ""
                        
                        # Check if snippet contains relevant keywords
                        if any(keyword in snippet_text for keyword in ['semiconductor', 'electronics', 'technology', 'component', 'manufacturer']):
                            article_url = "https://en.wikipedia.org" + result['href']
                            article_response = requests.get(article_url)
                            
                            if article_response.status_code == 200:
                                return extract_wikipedia_info(BeautifulSoup(article_response.text, 'html.parser'), article_response.url)
                    
                    # If no relevant result found in snippets, just take the first result
                    if search_results:
                        article_url = "https://en.wikipedia.org" + search_results[0]['href']
                        article_response = requests.get(article_url)
                        
                        if article_response.status_code == 200:
                            return extract_wikipedia_info(BeautifulSoup(article_response.text, 'html.parser'), article_response.url)
                else:
                    # We're already on an article page (direct match)
                    return extract_wikipedia_info(soup, response.url)
        
        except Exception as e:
            print(f"Error searching for '{search_term}': {e}")
    
    # If all attempts fail
    return {'wikipedia_url': None}

def extract_wikipedia_info(soup, url):
    """Extract company information from a Wikipedia page"""
    result = {'wikipedia_url': url}
    
    # Verify this is actually a company page by looking for key terms in the first paragraph
    first_paragraph = soup.select_one('#mw-content-text > div > p:not(.mw-empty-elt)')
    if first_paragraph:
        paragraph_text = first_paragraph.text.lower()
        company_indicators = ['company', 'corporation', 'manufacturer', 'industry', 'technology', 'electronics', 'semiconductor']
        
        # Only proceed if this looks like a company page
        if any(indicator in paragraph_text for indicator in company_indicators):
            result['description'] = first_paragraph.text.strip()
            
            # Check for infobox
            infobox = soup.select_one('.infobox')
            if infobox:
                # Get headquarters
                hq_row = infobox.select_one('th:-soup-contains("Headquarters")')
                if hq_row and hq_row.find_next('td'):
                    result['headquarters'] = hq_row.find_next('td').text.strip()
                
                # Get founded date
                founded_row = infobox.select_one('th:-soup-contains("Founded")')
                if founded_row and founded_row.find_next('td'):
                    result['founded'] = founded_row.find_next('td').text.strip()
                
                # Get website
                website_row = infobox.select_one('th:-soup-contains("Website")')
                if website_row and website_row.find_next('td'):
                    website_link = website_row.find_next('td').find('a')
                    if website_link and 'href' in website_link.attrs:
                        result['website'] = website_link['href']
                        
                # Get industry
                industry_row = infobox.select_one('th:-soup-contains("Industry")')
                if industry_row and industry_row.find_next('td'):
                    result['industry'] = industry_row.find_next('td').text.strip()
    
    return result


def main():
    # Extract companies from component data
    print("Extracting manufacturers and sellers...")
    companies = extract_companies()
    
    print(f"Found {len(companies['manufacturers'])} manufacturers and {len(companies['sellers'])} sellers")
    
    # Create a list of all companies with their roles
    all_companies = []
    
    # Add manufacturers
    for name in companies['manufacturers']:
        all_companies.append({
            'company_name': name,
            'is_manufacturer': True,
            'is_seller': name in companies['sellers']
        })
    
    # Add sellers that aren't already added as manufacturers
    for name in companies['sellers']:
        if name not in companies['manufacturers']:
            all_companies.append({
                'company_name': name,
                'is_manufacturer': False,
                'is_seller': True
            })
    
    # Prioritize manufacturers first
    all_companies.sort(key=lambda x: (0 if x['is_manufacturer'] else 1, x['company_name']))
    
    # Look up each company on Wikipedia
    print("\nLooking up companies on Wikipedia...")
    for i, company in enumerate(all_companies):
        print(f"[{i+1}/{len(all_companies)}] Looking up {company['company_name']}...")
        
        # Search Wikipedia
        wiki_info = search_wikipedia(company['company_name'])
        
        # Add wiki info to company
        for key, value in wiki_info.items():
            company[key] = value
    
    # Create DataFrame and save to CSV
    df = pd.DataFrame(all_companies)
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)
    
    # Print statistics
    found_count = sum(1 for company in all_companies if company.get('wikipedia_url'))
    print(f"\nFound Wikipedia information for {found_count} out of {len(all_companies)} companies")
    print(f"Results saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()