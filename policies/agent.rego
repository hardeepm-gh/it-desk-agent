package agent
default allow = false
allow if { input.tool in {"ticket_get","asset_get","kb_search","kb_get_doc","check_status"} }
allow if { input.tool in {"clear_print_queue","reset_wifi"}; input.risk == "low" }
decision := "require_approval" if { input.tool in {"reset_password","unlock_account"} }
