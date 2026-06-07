#!/usr/bin/env python3
"""
Jira/Confluence Context Fetcher
Fetches ticket details and Confluence pages for AI context

Author: Jayanti Mahata
Github: @Jayanti-Mahata
"""

import argparse
import json
import sys
import urllib3
from pathlib import Path
from atlassian import Jira, Confluence

# Suppress SSL warnings for self-signed certificates
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class ConfigManager:
    """Manages configuration loading and validation"""
    
    def __init__(self, config_path="config/config.json"):
        # Store config file path for loading
        self.config_path = Path(config_path)
        self.config = None
    
    def load(self):
        """Load configuration from file"""
        if not self.config_path.exists():
            print(f"Error: Configuration file '{self.config_path}' not found.")
            print("\nTo create a configuration file:")
            print("1. Copy config/config.template.json to config/config.json")
            print("2. Fill in your Jira and Confluence credentials")
            print("\nOr run the setup script: scripts/setup.ps1 (Windows) or scripts/setup.sh (Unix)")
            sys.exit(1)
        
        try:
            with open(self.config_path, 'r') as f:
                self.config = json.load(f)
            self.validate()
            return self.config
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in {self.config_path}: {e}")
            sys.exit(1)
    
    def validate(self):
        """Validate required configuration fields"""
        # Required fields for both Jira and Confluence
        required_jira = ['url', 'email', 'api_token', 'auth_type']
        required_confluence = ['url', 'email', 'api_token', 'auth_type']
        
        for field in required_jira:
            if field not in self.config.get('jira', {}):
                print(f"Error: Missing required field 'jira.{field}' in config")
                sys.exit(1)
        
        for field in required_confluence:
            if field not in self.config.get('confluence', {}):
                print(f"Error: Missing required field 'confluence.{field}' in config")
                sys.exit(1)


def is_cloud_url(url):
    """Detect if URL is a Cloud instance (*.atlassian.net)"""
    # Cloud instances have atlassian.net in their URL
    return 'atlassian.net' in url


def create_jira_client(config):
    """Create and return a Jira client based on configuration"""
    jira_config = config['jira']
    is_cloud = is_cloud_url(jira_config['url'])
    auth_type = jira_config['auth_type']
    
    # Warn if auth type doesn't match instance type
    # Cloud uses basic auth, Server uses PAT
    if is_cloud and auth_type != 'basic':
        print(f"Warning: Cloud URL detected but auth_type is '{auth_type}'. Cloud typically uses 'basic' auth.")
    elif not is_cloud and auth_type != 'pat':
        print(f"Warning: Server URL detected but auth_type is '{auth_type}'. Server typically uses 'pat' auth.")
    
    try:
        if auth_type == 'pat':
            # PAT authentication for self-hosted Server instances
            client = Jira(
                url=jira_config['url'],
                token=jira_config['api_token'],
                cloud=False,
                verify_ssl=False
            )
        else:  # basic
            # Basic authentication for Cloud instances
            client = Jira(
                url=jira_config['url'],
                username=jira_config['email'],
                password=jira_config['api_token'],
                cloud=True,
                verify_ssl=True
            )
        
        # Test connection by fetching server info
        client.get_server_info()
        return client
    
    except Exception as e:
        print(f"Error connecting to Jira: {e}")
        if '401' in str(e) or 'Unauthorized' in str(e):
            print("\nTroubleshooting:")
            print("- Check that your API token is correct")
            print("- Verify auth_type matches your instance (Cloud=basic, Server=pat)")
        elif 'SSL' in str(e):
            print("\nTroubleshooting:")
            print("- SSL error occurred. Try setting verify_ssl=False in config for self-signed certificates")
        sys.exit(1)


def create_confluence_client(config):
    """Create and return a Confluence client based on configuration"""
    conf_config = config['confluence']
    is_cloud = is_cloud_url(conf_config['url'])
    auth_type = conf_config['auth_type']
    
    # Warn if auth type doesn't match instance type
    # Cloud uses basic auth, Server uses PAT
    if is_cloud and auth_type != 'basic':
        print(f"Warning: Cloud URL detected but auth_type is '{auth_type}'. Cloud typically uses 'basic' auth.")
    elif not is_cloud and auth_type != 'pat':
        print(f"Warning: Server URL detected but auth_type is '{auth_type}'. Server typically uses 'pat' auth.")
    
    try:
        if auth_type == 'pat':
            # PAT authentication for self-hosted Server instances
            client = Confluence(
                url=conf_config['url'],
                token=conf_config['api_token'],
                cloud=False,
                verify_ssl=False
            )
        else:  # basic
            # Basic authentication for Cloud instances
            client = Confluence(
                url=conf_config['url'],
                username=conf_config['email'],
                password=conf_config['api_token'],
                cloud=True,
                verify_ssl=True
            )
        
        # Test connection by fetching spaces
        client.get_all_spaces(limit=1)
        return client
    
    except Exception as e:
        print(f"Error connecting to Confluence: {e}")
        if '401' in str(e) or 'Unauthorized' in str(e):
            print("\nTroubleshooting:")
            print("- Check that your API token is correct")
            print("- Verify auth_type matches your instance (Cloud=basic, Server=pat)")
        elif 'SSL' in str(e):
            print("\nTroubleshooting:")
            print("- SSL error occurred. Try setting verify_ssl=False in config for self-signed certificates")
        sys.exit(1)


def format_ticket(ticket):
    """Format ticket details for AI consumption - returns structured dict"""
    if ticket is None:
        return {"error": "Ticket data is None"}
    
    # Handle None values for nested fields
    assignee = ticket.get('fields', {}).get('assignee')
    reporter = ticket.get('fields', {}).get('reporter')
    priority = ticket.get('fields', {}).get('priority')
    issuetype = ticket.get('fields', {}).get('issuetype')
    status = ticket.get('fields', {}).get('status')
    
    # Extract description
    description = ticket.get('fields', {}).get('description', '')
    if description:
        if isinstance(description, dict):
            description = extract_text_from_adf(description)
        else:
            description = str(description)
    
    # Extract custom fields (excluding standard fields)
    custom_fields = {}
    for field_name, field_value in ticket.get('fields', {}).items():
        if field_name not in ['summary', 'status', 'assignee', 'reporter', 'priority', 
                            'issuetype', 'created', 'updated', 'description', 'comment',
                            'subtasks', 'issuelinks', 'attachment', 'project', 'creator',
                            'timespent', 'timeoriginalestimate', 'aggregatetimespent',
                            'worklog', 'votes', 'watches', 'lastViewed', 'created',
                            'updated', 'statuscategorychangedate', 'resolution',
                            'resolutiondate', 'workratio', 'aggregateprogress',
                            'progress', 'components', 'fixVersions', 'versions',
                            'duedate', 'environment', 'labels', 'security',
                            'attachment', 'comment', 'subtasks', 'issuelinks']:
            if field_value and not field_name.startswith('custom'):
                custom_fields[field_name] = field_value
    
    # Extract subtasks
    subtasks = []
    for subtask in ticket.get('fields', {}).get('subtasks', []):
        subtasks.append({
            'key': subtask.get('key', 'N/A'),
            'summary': subtask.get('fields', {}).get('summary', 'N/A')
        })
    
    # Extract linked issues
    linked_issues = []
    for link in ticket.get('fields', {}).get('issuelinks', []):
        outward = link.get('outwardIssue', {})
        inward = link.get('inwardIssue', {})
        if outward:
            linked_issues.append({
                'type': link.get('type', {}).get('outward', 'related'),
                'key': outward.get('key', 'N/A'),
                'summary': outward.get('fields', {}).get('summary', 'N/A')
            })
        elif inward:
            linked_issues.append({
                'type': link.get('type', {}).get('inward', 'related'),
                'key': inward.get('key', 'N/A'),
                'summary': inward.get('fields', {}).get('summary', 'N/A')
            })
    
    # Extract comments
    comments = []
    for comment in ticket.get('fields', {}).get('comment', {}).get('comments', []):
        author = comment.get('author', {}).get('displayName', 'Unknown')
        created = comment.get('created', 'N/A')
        body = comment.get('body', '')
        if isinstance(body, dict):
            body = extract_text_from_adf(body)
        comments.append({
            'author': author,
            'created': created,
            'body': body
        })
    
    # Return structured data
    return {
        'key': ticket.get('key', 'N/A'),
        'summary': ticket.get('fields', {}).get('summary', 'N/A'),
        'status': status.get('name', 'N/A') if status else 'N/A',
        'assignee': assignee.get('displayName', 'Unassigned') if assignee else 'Unassigned',
        'reporter': reporter.get('displayName', 'N/A') if reporter else 'N/A',
        'priority': priority.get('name', 'N/A') if priority else 'N/A',
        'issue_type': issuetype.get('name', 'N/A') if issuetype else 'N/A',
        'created': ticket.get('fields', {}).get('created', 'N/A'),
        'updated': ticket.get('fields', {}).get('updated', 'N/A'),
        'description': description,
        'custom_fields': custom_fields,
        'subtasks': subtasks,
        'linked_issues': linked_issues,
        'comments': comments
    }
    
    # Description
    description = ticket.get('fields', {}).get('description', '')
    if description:
        if isinstance(description, dict):
            # Handle Atlassian Document Format
            content = extract_text_from_adf(description)
        else:
            content = str(description)
        output.append(f"\n--- Description ---\n{content}")
    
    # Extract custom fields (excluding standard fields)
    custom_fields = {}
    for field_name, field_value in ticket.get('fields', {}).items():
        # Skip standard fields and empty custom fields
        if field_name not in ['summary', 'status', 'assignee', 'reporter', 'priority', 
                            'issuetype', 'created', 'updated', 'description', 'comment',
                            'subtasks', 'issuelinks', 'attachment']:
            if field_value and not field_name.startswith('custom'):
                custom_fields[field_name] = field_value
    
    if custom_fields:
        output.append("\n--- Custom Fields ---")
        for field, value in custom_fields.items():
            output.append(f"{field}: {value}")
    
    # Subtasks
    subtasks = ticket.get('fields', {}).get('subtasks', [])
    if subtasks:
        output.append("\n--- Subtasks ---")
        for subtask in subtasks:
            output.append(f"- {subtask.get('key', 'N/A')}: {subtask.get('fields', {}).get('summary', 'N/A')}")
    
    # Linked issues
    linked_issues = ticket.get('fields', {}).get('issuelinks', [])
    if linked_issues:
        output.append("\n--- Linked Issues ---")
        for link in linked_issues:
            outward = link.get('outwardIssue', {})
            inward = link.get('inwardIssue', {})
            if outward:
                output.append(f"- {link.get('type', {}).get('outward', 'related')} {outward.get('key', 'N/A')}: {outward.get('fields', {}).get('summary', 'N/A')}")
            elif inward:
                output.append(f"- {link.get('type', {}).get('inward', 'related')} {inward.get('key', 'N/A')}: {inward.get('fields', {}).get('summary', 'N/A')}")
    
    # Comments
    comments = ticket.get('fields', {}).get('comment', {}).get('comments', [])
    if comments:
        output.append("\n--- Comments ---")
        for comment in comments:
            author = comment.get('author', {}).get('displayName', 'Unknown')
            created = comment.get('created', 'N/A')
            body = comment.get('body', '')
            if isinstance(body, dict):
                body = extract_text_from_adf(body)
            output.append(f"\n[{created}] {author}:")
            output.append(body)
    
    return '\n'.join(output)


def extract_text_from_adf(adf):
    """Extract plain text from Atlassian Document Format (ADF)"""
    if not isinstance(adf, dict):
        return str(adf)
    
    content = adf.get('content', [])
    text_parts = []
    
    # Recursively traverse ADF structure to extract text nodes
    def traverse(node):
        if isinstance(node, dict):
            if node.get('type') == 'text':
                text_parts.append(node.get('text', ''))
            if 'content' in node:
                for child in node['content']:
                    traverse(child)
        elif isinstance(node, list):
            for item in node:
                traverse(item)
    
    traverse(content)
    return ' '.join(text_parts)


def format_page(page):
    """Format Confluence page for AI consumption - returns structured dict"""
    if page is None:
        return {"error": "Page data is None"}
    
    # Extract and clean page content
    body = page.get('body', {})
    content = ''
    if body:
        storage = body.get('storage', {})
        if storage:
            # Confluence stores content as HTML in storage format
            content = storage.get('value', '')
            # Strip HTML tags for cleaner AI-readable output
            import re
            content = re.sub(r'<[^>]+>', '\n', content)
            content = re.sub(r'\n+', '\n', content).strip()
    
    # Return structured data
    return {
        'title': page.get('title', 'N/A'),
        'space': page.get('space', {}).get('key', 'N/A'),
        'url': page.get('_links', {}).get('webui', 'N/A'),
        'created_by': page.get('history', {}).get('createdBy', {}).get('displayName', 'N/A'),
        'version': page.get('version', {}).get('number', 'N/A'),
        'content': content
    }


def ticket_to_text(ticket_data):
    """Convert structured ticket data to text format"""
    if 'error' in ticket_data:
        return ticket_data['error']
    
    output = []
    output.append(f"=== Ticket: {ticket_data.get('key', 'N/A')} ===")
    output.append(f"Summary: {ticket_data.get('summary', 'N/A')}")
    output.append(f"Status: {ticket_data.get('status', 'N/A')}")
    output.append(f"Assignee: {ticket_data.get('assignee', 'Unassigned')}")
    output.append(f"Reporter: {ticket_data.get('reporter', 'N/A')}")
    output.append(f"Priority: {ticket_data.get('priority', 'N/A')}")
    output.append(f"Issue Type: {ticket_data.get('issue_type', 'N/A')}")
    output.append(f"Created: {ticket_data.get('created', 'N/A')}")
    output.append(f"Updated: {ticket_data.get('updated', 'N/A')}")
    
    if ticket_data.get('description'):
        output.append(f"\n--- Description ---\n{ticket_data['description']}")
    
    if ticket_data.get('custom_fields'):
        output.append("\n--- Custom Fields ---")
        for field, value in ticket_data['custom_fields'].items():
            output.append(f"{field}: {value}")
    
    if ticket_data.get('subtasks'):
        output.append("\n--- Subtasks ---")
        for subtask in ticket_data['subtasks']:
            output.append(f"- {subtask['key']}: {subtask['summary']}")
    
    if ticket_data.get('linked_issues'):
        output.append("\n--- Linked Issues ---")
        for link in ticket_data['linked_issues']:
            output.append(f"- {link['type']} {link['key']}: {link['summary']}")
    
    if ticket_data.get('comments'):
        output.append("\n--- Comments ---")
        for comment in ticket_data['comments']:
            output.append(f"\n[{comment['created']}] {comment['author']}:")
            output.append(comment['body'])
    
    return '\n'.join(output)


def ticket_to_markdown(ticket_data):
    """Convert structured ticket data to Markdown format"""
    if 'error' in ticket_data:
        return f"# Error\n\n{ticket_data['error']}"
    
    md = []
    md.append(f"# Ticket: {ticket_data.get('key', 'N/A')}\n")
    md.append(f"**Summary:** {ticket_data.get('summary', 'N/A')}\n")
    md.append(f"**Status:** {ticket_data.get('status', 'N/A')}\n")
    md.append(f"**Assignee:** {ticket_data.get('assignee', 'Unassigned')}\n")
    md.append(f"**Reporter:** {ticket_data.get('reporter', 'N/A')}\n")
    md.append(f"**Priority:** {ticket_data.get('priority', 'N/A')}\n")
    md.append(f"**Issue Type:** {ticket_data.get('issue_type', 'N/A')}\n")
    md.append(f"**Created:** {ticket_data.get('created', 'N/A')}\n")
    md.append(f"**Updated:** {ticket_data.get('updated', 'N/A')}\n")
    
    if ticket_data.get('description'):
        md.append(f"\n## Description\n\n{ticket_data['description']}\n")
    
    if ticket_data.get('custom_fields'):
        md.append("\n## Custom Fields\n\n")
        for field, value in ticket_data['custom_fields'].items():
            # Convert dict values to string representation
            if isinstance(value, dict):
                value_str = str(value)
            else:
                value_str = str(value)
            md.append(f"- **{field}:** {value_str}\n")
    
    if ticket_data.get('subtasks'):
        md.append("\n## Subtasks\n\n")
        for subtask in ticket_data['subtasks']:
            md.append(f"- [{subtask['key']}] {subtask['summary']}\n")
    
    if ticket_data.get('linked_issues'):
        md.append("\n## Linked Issues\n\n")
        for link in ticket_data['linked_issues']:
            md.append(f"- {link['type']} [{link['key']}] {link['summary']}\n")
    
    if ticket_data.get('comments'):
        md.append("\n## Comments\n\n")
        for comment in ticket_data['comments']:
            md.append(f"### {comment['author']} - {comment['created']}\n\n")
            md.append(f"{comment['body']}\n\n")
    
    return ''.join(md)


def page_to_text(page_data):
    """Convert structured page data to text format"""
    if 'error' in page_data:
        return page_data['error']
    
    output = []
    output.append(f"=== Page: {page_data.get('title', 'N/A')} ===")
    output.append(f"Space: {page_data.get('space', 'N/A')}")
    output.append(f"URL: {page_data.get('url', 'N/A')}")
    output.append(f"Created: {page_data.get('created_by', 'N/A')}")
    output.append(f"Version: {page_data.get('version', 'N/A')}")
    
    if page_data.get('content'):
        output.append(f"\n--- Content ---\n{page_data['content']}")
    
    return '\n'.join(output)


def page_to_markdown(page_data):
    """Convert structured page data to Markdown format"""
    if 'error' in page_data:
        return f"# Error\n\n{page_data['error']}"
    
    md = []
    md.append(f"# Page: {page_data.get('title', 'N/A')}\n")
    md.append(f"**Space:** {page_data.get('space', 'N/A')}\n")
    md.append(f"**URL:** {page_data.get('url', 'N/A')}\n")
    md.append(f"**Created by:** {page_data.get('created_by', 'N/A')}\n")
    md.append(f"**Version:** {page_data.get('version', 'N/A')}\n")
    
    if page_data.get('content'):
        md.append(f"\n## Content\n\n{page_data['content']}\n")
    
    return ''.join(md)


def main():
    parser = argparse.ArgumentParser(
        description='Fetch Jira tickets and Confluence pages for AI context',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python context_fetcher.py --ticket PROJ-123
  python context_fetcher.py --search "error in login"
  python context_fetcher.py --space DOC --page-title "API Documentation"
  python context_fetcher.py --ticket PROJ-123 --output ticket_info.txt
  python context_fetcher.py --ticket PROJ-123 --format json --output ticket.json
  python context_fetcher.py --ticket PROJ-123 --format md --output ticket.md
        """
    )
    
    parser.add_argument('--ticket', help='Jira ticket key (e.g., PROJ-123)')
    parser.add_argument('--search', help='JQL search query')
    parser.add_argument('--space', help='Confluence space key')
    parser.add_argument('--page-title', help='Confluence page title')
    parser.add_argument('--output', '-o', help='Output file path (default: stdout)')
    parser.add_argument('--format', '-f', choices=['text', 'json', 'md'], default='text', help='Output format: text, json, or md (default: text)')
    parser.add_argument('--config', '-c', default='config/config.json', help='Config file path (default: config/config.json)')
    
    args = parser.parse_args()
    
    # Load configuration from file
    config_manager = ConfigManager(args.config)
    config = config_manager.load()
    
    # Determine which operation to perform based on arguments
    if args.ticket:
        # Fetch single ticket
        print(f"Fetching ticket: {args.ticket}")
        jira = create_jira_client(config)
        try:
            ticket = jira.issue(args.ticket, expand='changelog,comments')
            if ticket is None:
                print(f"Error: Ticket {args.ticket} not found")
                sys.exit(1)
            ticket_data = format_ticket(ticket)
            
            # Convert to requested format
            if args.format == 'json':
                output = json.dumps(ticket_data, indent=2)
            elif args.format == 'md':
                output = ticket_to_markdown(ticket_data)
            else:
                output = ticket_to_text(ticket_data)
        except Exception as e:
            print(f"Error fetching ticket: {e}")
            sys.exit(1)
    
    elif args.search:
        # Search tickets using JQL query
        print(f"Searching with JQL: {args.search}")
        jira = create_jira_client(config)
        try:
            tickets = jira.jql(args.search)
            issues = tickets.get('issues', [])
            if not issues:
                print("No issues found matching your search.")
                sys.exit(0)
            
            # Format each ticket
            tickets_data = [format_ticket(issue) for issue in issues]
            
            # Convert to requested format
            if args.format == 'json':
                output = json.dumps(tickets_data, indent=2)
            elif args.format == 'md':
                output = '\n\n---\n\n'.join([ticket_to_markdown(t) for t in tickets_data])
            else:
                output = '\n' + '='*80 + '\n\n'.join([ticket_to_text(t) for t in tickets_data])
        except Exception as e:
            print(f"Error searching tickets: {e}")
            sys.exit(1)
    
    elif args.space and args.page_title:
        # Fetch Confluence page by space and title
        print(f"Fetching page: {args.page_title} from space: {args.space}")
        confluence = create_confluence_client(config)
        try:
            page = confluence.get_page_by_title(args.space, args.page_title, expand='body.storage,version,history')
            page_data = format_page(page)
            
            # Convert to requested format
            if args.format == 'json':
                output = json.dumps(page_data, indent=2)
            elif args.format == 'md':
                output = page_to_markdown(page_data)
            else:
                output = page_to_text(page_data)
        except Exception as e:
            print(f"Error fetching page: {e}")
            sys.exit(1)
    
    else:
        parser.print_help()
        print("\nError: Please specify one of: --ticket, --search, or (--space + --page-title)")
        sys.exit(1)
    
    # Output result to file or stdout
    if args.output:
        # Auto-adjust file extension based on format if not specified
        output_path = args.output
        if args.format == 'json' and not output_path.endswith('.json'):
            output_path = output_path.rsplit('.', 1)[0] + '.json' if '.' in output_path else output_path + '.json'
        elif args.format == 'md' and not output_path.endswith('.md'):
            output_path = output_path.rsplit('.', 1)[0] + '.md' if '.' in output_path else output_path + '.md'
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"\nOutput saved to: {output_path}")
    else:
        print("\n" + output)


if __name__ == '__main__':
    main()
