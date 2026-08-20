# Security policy

Assentia is a policy and enforcement component. A bypass that causes an integrated agent to grant consent beyond the configured policy is considered security-relevant.

Please do not publish a working bypass before maintainers have had a reasonable opportunity to assess it. Until a dedicated security address is published, open a GitHub issue containing only a minimal description and request a private reporting channel. Do not include secrets, tokens, private browsing data, or exploit details in the public issue.

## Trust boundary

Assentia MCP can constrain a cooperating agent. It cannot force a malicious or incorrectly integrated agent to call the MCP tool. Strong enforcement requires the browser or automation host to make Assentia's decision mandatory before consent UI interaction.


Assentia is maintained as an open-source Caledapt project. See https://caledapt.com for project information.
