# PraXis OS Fish shell completions for praxis and praxis-os

set -l commands status doctor gates formal-verify self-test ship swarm build mcp-stdio db

set -l presets flocafe orderix awanon walify odoo woocommerce n8n ai-swarm osint-gov content-funnel data-sheet stitch-cowork motion-studio dag-orchestrator knowledge-rag interactive-app

# Disable file completions unless requested
complete -c praxis -f
complete -c praxis-os -f

# Subcommands
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a status -d "Show live PraXis OS status and hardware metrics"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a doctor -d "Run diagnostic environment check"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a gates -d "Execute 12-Gate Proof-of-Done scorecard"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a formal-verify -d "Run Z3 mathematical invariant proofs"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a self-test -d "Run master self-test suite"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a ship -d "Run 16-Stage Autonomous Release Pipeline"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a swarm -d "Execute multi-agent autonomous swarm"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a build -d "Synthesize living software product from cartridge"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a db -d "Manage SQLite WAL database"
complete -c praxis -n "not __fish_seen_subcommand_from $commands" -a mcp-stdio -d "Start stdio JSON-RPC 2.0 MCP server"

# Options for build and ship
complete -c praxis -n "__fish_seen_subcommand_from build ship" -s p -l preset -d "Select domain cartridge preset" -r -a "$presets"
complete -c praxis -n "__fish_seen_subcommand_from build" -s o -l objective -d "Build objective" -r
complete -c praxis -n "__fish_seen_subcommand_from doctor" -l fix -d "Auto-fix detected issues"
complete -c praxis -n "__fish_seen_subcommand_from self-test" -s v -l verbose -d "Verbose output"
complete -c praxis -n "__fish_seen_subcommand_from db" -a "migrate tables stats" -d "DB action"

# Mirror completions for praxis-os
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a status -d "Show live PraXis OS status and hardware metrics"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a doctor -d "Run diagnostic environment check"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a gates -d "Execute 12-Gate Proof-of-Done scorecard"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a formal-verify -d "Run Z3 mathematical invariant proofs"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a self-test -d "Run master self-test suite"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a ship -d "Run 16-Stage Autonomous Release Pipeline"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a swarm -d "Execute multi-agent autonomous swarm"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a build -d "Synthesize living software product from cartridge"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a db -d "Manage SQLite WAL database"
complete -c praxis-os -n "not __fish_seen_subcommand_from $commands" -a mcp-stdio -d "Start stdio JSON-RPC 2.0 MCP server"
complete -c praxis-os -n "__fish_seen_subcommand_from build ship" -s p -l preset -d "Select domain cartridge preset" -r -a "$presets"
complete -c praxis-os -n "__fish_seen_subcommand_from build" -s o -l objective -d "Build objective" -r
complete -c praxis-os -n "__fish_seen_subcommand_from doctor" -l fix -d "Auto-fix detected issues"
complete -c praxis-os -n "__fish_seen_subcommand_from self-test" -s v -l verbose -d "Verbose output"
complete -c praxis-os -n "__fish_seen_subcommand_from db" -a "migrate tables stats" -d "DB action"
