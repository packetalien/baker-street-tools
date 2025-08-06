<#
.SYNOPSIS
    Simulates realistic email activity for cybersecurity training and demo environments.

.DESCRIPTION
    This script automates Outlook operations to simulate realistic email activity patterns,
    including sending emails, reading emails, and replying to messages. Designed for
    cyber range environments and XSIAM data ingestion testing.

.PARAMETER UserCount
    Number of users to simulate. Default is 10.

.PARAMETER EmailsPerRecipient
    Number of emails to send per recipient in initial batch. Default is 25.

.PARAMETER ReadEmailCount
    Number of emails to read per cycle. Default is 5.

.PARAMETER ReplyCount
    Number of emails to reply to per cycle. Default is 1.

.PARAMETER CycleCount
    Number of read/reply cycles to perform. Default is 45.

.PARAMETER InitialMessage
    Message content for initial batch emails. Default is XSIAM data ingestion message.

.PARAMETER ReplyMessage
    Message content for reply emails. Default is XSIAM data ingestion message.

.EXAMPLE
    .\Outlook Activity.ps1
    Runs the script with default settings.

.EXAMPLE
    .\Outlook Activity.ps1 -UserCount 5 -CycleCount 10
    Runs the script with 5 users and 10 cycles.

.NOTES
    Author: User Traffic Generator Team
    Version: 1.0.0
    Requires: PowerShell 5.1+, Microsoft Outlook
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 50)]
    [int]$UserCount = 10,
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 100)]
    [int]$EmailsPerRecipient = 25,
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 20)]
    [int]$ReadEmailCount = 5,
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 10)]
    [int]$ReplyCount = 1,
    
    [Parameter(Mandatory = $false)]
    [ValidateRange(1, 100)]
    [int]$CycleCount = 45,
    
    [Parameter(Mandatory = $false)]
    [ValidateNotNullOrEmpty()]
    [string]$InitialMessage = "This is a starter message to populate the XSIAM data ingestion metrics",
    
    [Parameter(Mandatory = $false)]
    [ValidateNotNullOrEmpty()]
    [string]$ReplyMessage = "This is to populate the XSIAM data ingestion metrics"
)

# Define the users involved in the automation
$script:Users = @(
    "user1@example.com",
    "user2@example.com",
    "user3@example.com",
    "user4@example.com",
    "user5@example.com",
    "user6@example.com",
    "user7@example.com",
    "user8@example.com",
    "user9@example.com",
    "user10@example.com"
)

# Global Outlook object
$script:Outlook = $null

<#
.SYNOPSIS
    Opens Microsoft Outlook or connects to existing instance.

.DESCRIPTION
    Attempts to connect to an existing Outlook instance or starts a new one.
    Includes proper error handling and waiting for Outlook to initialize.

.EXAMPLE
    $outlook = Open-Outlook
    Opens or connects to Outlook and returns the application object.
#>
function Open-Outlook {
    [CmdletBinding()]
    param()
    
    try {
        Write-Verbose "Attempting to connect to existing Outlook instance..."
        $outlook = [Runtime.InteropServices.Marshal]::GetActiveObject("Outlook.Application")
        Write-Output "Successfully connected to existing Outlook instance."
    }
    catch {
        Write-Output "Outlook is not running. Starting Outlook..."
        try {
            Start-Process "outlook.exe"
            # Wait for Outlook to open and initialize
            Start-Sleep -Seconds 10
            $outlook = New-Object -ComObject Outlook.Application
            Write-Output "Outlook started successfully."
        }
        catch {
            throw "Failed to start Outlook: $($_.Exception.Message)"
        }
    }
    
    if ($null -eq $outlook) {
        throw "Failed to obtain Outlook application object."
    }
    
    return $outlook
}

<#
.SYNOPSIS
    Gets the current user's Outlook email address.

.DESCRIPTION
    Retrieves the email address of the currently logged-in Outlook user.

.PARAMETER Outlook
    Reference to the Outlook application object.

.EXAMPLE
    $currentUser = Get-CurrentUser -Outlook $outlook
    Gets the current user's email address.
#>
function Get-CurrentUser {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNull()]
        [ref]$Outlook
    )
    
    try {
        $namespace = $Outlook.Value.GetNamespace("MAPI")
        $currentUser = $namespace.CurrentUser.Address
        Write-Output "Current user: $currentUser"
        return $currentUser
    }
    catch {
        throw "Failed to get current user: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Sends initial batch of emails to populate the system.

.DESCRIPTION
    Sends a specified number of emails to each recipient to create initial
    email traffic for monitoring and analysis.

.PARAMETER Recipients
    Array of email addresses to send emails to.

.PARAMETER InitialMessage
    Message content for the emails.

.PARAMETER EmailsPerRecipient
    Number of emails to send per recipient.

.EXAMPLE
    Send-InitialBatch -Recipients $recipients -EmailsPerRecipient 25
    Sends 25 emails to each recipient.
#>
function Send-InitialBatch {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string[]]$Recipients,
        
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$InitialMessage = "This is a starter message to populate the XSIAM data ingestion metrics",
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 100)]
        [int]$EmailsPerRecipient = 25
    )
    
    Write-Output "Starting initial batch email sending..."
    Write-Output "Recipients: $($Recipients.Count)"
    Write-Output "Emails per recipient: $EmailsPerRecipient"
    
    $totalEmails = $Recipients.Count * $EmailsPerRecipient
    $emailCount = 0
    
    foreach ($recipient in $Recipients) {
        for ($i = 0; $i -lt $EmailsPerRecipient; $i++) {
            try {
                $mail = $script:Outlook.CreateItem(0) # 0: olMailItem
                $mail.To = $recipient
                $mail.Subject = "Starter Email - $($i + 1)"
                $mail.Body = $InitialMessage
                $mail.Send()
                
                $emailCount++
                Write-Progress -Activity "Sending Initial Emails" -Status "Email $emailCount of $totalEmails" -PercentComplete (($emailCount / $totalEmails) * 100)
                
                # Slight delay to prevent being flagged as spam
                Start-Sleep -Milliseconds 200
            }
            catch {
                Write-Warning "Failed to send email to $recipient: $($_.Exception.Message)"
            }
        }
    }
    
    Write-Output "Initial batch email sending completed. Sent $emailCount emails."
}

<#
.SYNOPSIS
    Reads emails from the inbox to simulate user activity.

.DESCRIPTION
    Reads a specified number of unread emails from the inbox, displaying them
    briefly to simulate realistic user behavior.

.PARAMETER NumberOfEmailsToRead
    Number of emails to read per cycle.

.EXAMPLE
    Read-Emails -NumberOfEmailsToRead 5
    Reads 5 emails from the inbox.
#>
function Read-Emails {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 20)]
        [int]$NumberOfEmailsToRead = 5
    )
    
    try {
        $namespace = $script:Outlook.GetNamespace("MAPI")
        $inbox = $namespace.GetDefaultFolder([Microsoft.Office.Interop.Outlook.OlDefaultFolders]::olFolderInbox)
        $emails = $inbox.Items

        $count = 0
        $readCount = 0
        
        Write-Output "Reading emails from inbox..."
        
        foreach ($email in $emails) {
            if ($count -ge $NumberOfEmailsToRead) {
                break
            }

            if ($email.UnRead -eq $true) {
                try {
                    Write-Output "Reading email from: $($email.SenderName) with subject: $($email.Subject)"
                    $email.Display()
                    Start-Sleep -Seconds 6
                    $email.UnRead = $false
                    $readCount++
                }
                catch {
                    Write-Warning "Failed to read email: $($_.Exception.Message)"
                }
            }
            $count++
        }
        
        Write-Output "Read $readCount emails from inbox."
    }
    catch {
        Write-Warning "Failed to read emails: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Replies to emails in the inbox to simulate user responses.

.DESCRIPTION
    Finds read emails and sends replies to simulate realistic email communication patterns.

.PARAMETER ReplyMessage
    Message content for the replies.

.PARAMETER NumberOfReplies
    Number of emails to reply to per cycle.

.EXAMPLE
    Reply-To-Emails -ReplyMessage "Thank you for your email" -NumberOfReplies 3
    Replies to 3 emails with the specified message.
#>
function Reply-To-Emails {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [ValidateNotNullOrEmpty()]
        [string]$ReplyMessage = "This is to populate the XSIAM data ingestion metrics",
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 10)]
        [int]$NumberOfReplies = 1
    )
    
    try {
        $namespace = $script:Outlook.GetNamespace("MAPI")
        $inbox = $namespace.GetDefaultFolder([Microsoft.Office.Interop.Outlook.OlDefaultFolders]::olFolderInbox)
        $emails = $inbox.Items

        $count = 0
        $replyCount = 0
        
        Write-Output "Replying to emails in inbox..."
        
        foreach ($email in $emails) {
            if ($count -ge $NumberOfReplies) {
                break
            }

            if ($email.UnRead -eq $false) {
                try {
                    Write-Output "Replying to email from: $($email.SenderName) with subject: $($email.Subject)"
                    $reply = $email.Reply()
                    $reply.Body = $ReplyMessage
                    $reply.Send()
                    $replyCount++
                }
                catch {
                    Write-Warning "Failed to reply to email: $($_.Exception.Message)"
                }
            }
            $count++
        }
        
        Write-Output "Replied to $replyCount emails."
    }
    catch {
        Write-Warning "Failed to reply to emails: $($_.Exception.Message)"
    }
}

<#
.SYNOPSIS
    Main function to orchestrate email activity simulation.

.DESCRIPTION
    Coordinates the entire email activity simulation process, including
    initial batch sending, reading, and replying cycles.

.PARAMETER CycleCount
    Number of read/reply cycles to perform.

.PARAMETER ReadEmailCount
    Number of emails to read per cycle.

.PARAMETER ReplyCount
    Number of emails to reply to per cycle.

.EXAMPLE
    Start-EmailActivitySimulation -CycleCount 45
    Performs 45 cycles of email reading and replying.
#>
function Start-EmailActivitySimulation {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 100)]
        [int]$CycleCount = 45,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 20)]
        [int]$ReadEmailCount = 5,
        
        [Parameter(Mandatory = $false)]
        [ValidateRange(1, 10)]
        [int]$ReplyCount = 1
    )
    
    Write-Output "Starting email activity simulation..."
    Write-Output "Cycles: $CycleCount"
    Write-Output "Emails to read per cycle: $ReadEmailCount"
    Write-Output "Emails to reply to per cycle: $ReplyCount"
    Write-Output "---"
    
    for ($cycle = 0; $cycle -lt $CycleCount; $cycle++) {
        Write-Output "Starting cycle $($cycle + 1) of $CycleCount"
        
        Read-Emails -NumberOfEmailsToRead $ReadEmailCount
        Reply-To-Emails -ReplyMessage $ReplyMessage -NumberOfReplies $ReplyCount
        
        Write-Output "Completed cycle $($cycle + 1) of reading and replying."
        
        if ($cycle -lt ($CycleCount - 1)) {
            Write-Output "Waiting 5 seconds before next cycle..."
            Start-Sleep -Seconds 5
        }
    }
    
    Write-Output "---"
    Write-Output "Email activity simulation completed."
}

# Main script execution
try {
    Write-Output "User Traffic Generator - Email Activity Simulation"
    Write-Output "=================================================="
    
    # Open Outlook
    $script:Outlook = Open-Outlook
    
    # Get the current user
    $currentUser = Get-CurrentUser -Outlook ([ref]$script:Outlook)
    
    # Determine the recipients (all users except the current one)
    $recipients = $script:Users[0..($UserCount-1)] | Where-Object { $_ -ne $currentUser }
    
    Write-Output "Current user: $currentUser"
    Write-Output "Recipients: $($recipients.Count)"
    Write-Output "---"
    
    # Send initial batch of emails
    Send-InitialBatch -Recipients $recipients -InitialMessage $InitialMessage -EmailsPerRecipient $EmailsPerRecipient
    
    Write-Output "---"
    
    # Perform the main loop of reading and replying to emails
    Start-EmailActivitySimulation -CycleCount $CycleCount -ReadEmailCount $ReadEmailCount -ReplyCount $ReplyCount
}
catch {
    Write-Error "An error occurred during email activity simulation: $($_.Exception.Message)"
    exit 1
}
finally {
    if ($null -ne $script:Outlook) {
        Write-Output "Cleaning up Outlook connection..."
        [System.Runtime.Interopservices.Marshal]::ReleaseComObject($script:Outlook) | Out-Null
    }
}
