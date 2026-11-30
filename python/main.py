import sys

import config
import server

def main(protocol, provider, model, api_key, base_url, mcp_config_file):
    """
    Main entry point for the server.

    Parses command-line arguments for provider, model, API key, base URL,
    and MCP configuration file. Initializes and runs the server.
    """

    serv : server.Server
    match protocol:
        case "simple":
            serv = server.SimpleServer(
                stream_in=sys.stdin, 
                stream_out=sys.stdout,
                provider=provider,
                model=model,
                api_key=api_key,
                base_url=base_url,
                mcp_config_file=mcp_config_file
            )
        case "acp":
            serv = server.ACPServer(
                stream_in=sys.stdin,
                stream_out=sys.stdout,
                provider=provider,
                model=model,
                api_key=api_key,
                base_url=base_url,
                mcp_config_file=mcp_config_file
            )
        case _:
            pass 
    if serv:
        serv.run()

if __name__ == "__main__":
    main(
        protocol = sys.argv[1],
        provider = sys.argv[2] if len(sys.argv) > 2 else config.DEFAULT_PROVIDER_API,
        model = sys.argv[3] if len(sys.argv) > 3 else config.DEFAULT_MODEL,
        api_key = sys.argv[4] if len(sys.argv) > 4 else config.DEFAULT_API_KEY,
        base_url = sys.argv[5] if len(sys.argv) > 5 else config.DEFAULT_BASE_URL,
        mcp_config_file = sys.argv[6] if len(sys.argv) > 6 else config.DEFAULT_MCP_CONFIG_FILE
    )
