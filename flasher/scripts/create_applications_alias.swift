// Create a native Finder shortcut that accepts drops into /Applications.
import Foundation
let target = URL(fileURLWithPath: "/Applications", isDirectory: true)
let alias = URL(fileURLWithPath: CommandLine.arguments[1])
let data = try target.bookmarkData(options: .suitableForBookmarkFile,
                                 includingResourceValuesForKeys: nil, relativeTo: nil)
try URL.writeBookmarkData(data, to: alias)
let resolved = try URL(resolvingAliasFileAt: alias, options: .withoutUI)
precondition(resolved.path == "/Applications")
